"""Transactional outbox: idempotency, honest statuses, retries, gates, Postal webhooks, retention, retired kinds.

All addresses are fictitious (example.com / example.test, RFC 2606).
"""

import base64
import json
import smtplib
from datetime import timedelta

import pytest
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from django.core.cache import cache
from django.urls import reverse
from django.utils import timezone

from apps.outbox import render, service, tasks
from apps.outbox.email_service import RenderedEmail, SendResult
from apps.outbox.models import DeliveryEvent, OutboundEmail, mask_email
from apps.people.models import Employee

pytestmark = pytest.mark.django_db
S = OutboundEmail.Status


@pytest.fixture(autouse=True)
def _fresh_cache():
    cache.clear()
    yield
    cache.clear()


REAL_BUILD = render.build


@pytest.fixture(autouse=True)
def plain_message(monkeypatch):
    """The outbox mechanics do not depend on what a message says, so every row renders here as one short message. What
    the Academy's own kinds say is tested with the courses (apps/courses/mail.py)."""
    monkeypatch.setattr(render, "build", lambda email: render.Message(
        RenderedEmail("A message", "Text\n", "<p>Text</p>", email.language), "Preheader"))


@pytest.fixture
def person(db):
    return Employee.objects.create(full_name="Lina Haddad", email="lina@example.com", preferred_language="en")


# ---- Queueing ------------------------------------------------------------------------------------------------


def test_enqueue_is_idempotent(person, queued_emails, django_capture_on_commit_callbacks):
    with django_capture_on_commit_callbacks(execute=True):
        first, created = service.enqueue("course_passed", to_email="Lina@Example.com", language="en",
                                         idempotency_key="passed:test", person=person)
        again, created_again = service.enqueue("course_passed", to_email="lina@example.com", language="en",
                                               idempotency_key="passed:test", person=person)
    assert created and not created_again and first.pk == again.pk
    assert OutboundEmail.objects.count() == 1 and queued_emails == [first.pk]
    assert first.to_email == "lina@example.com"


def test_mask_email():
    assert mask_email("rania.k@example.com") == "ra***@ex***.com"
    assert mask_email("ab@x.org") == "a***@x***.org"
    assert mask_email("nonsense") == "***"


# ---- Statuses and retries ------------------------------------------------------------------------------------


def _queued(person, kind="course_passed", key="k1"):
    email, _ = service.enqueue(kind, to_email=person.email, language="en", idempotency_key=key, person=person)
    return email


def test_temporary_failures_retry_with_backoff_then_fail(person, monkeypatch, queued_emails, settings):
    settings.OUTBOX_MAX_ATTEMPTS = 3
    monkeypatch.setattr("apps.outbox.email_service.send",
                        lambda msg, mid, connection=None, **kw: SendResult(False, temporary=True, error_code="connection",
                                                                     error="refused"))
    countdowns = []
    monkeypatch.setattr(tasks.deliver, "apply_async",
                        lambda args=(), countdown=0, **kw: countdowns.append(countdown))
    email = _queued(person)
    assert tasks.deliver_now(email.pk) == S.QUEUED
    assert tasks.deliver_now(email.pk) == S.QUEUED
    assert tasks.deliver_now(email.pk) == S.FAILED
    email.refresh_from_db()
    assert email.attempts == 3 and email.last_error == "connection" and email.finished_at
    assert countdowns == [30, 60]


def test_permanent_failures_are_not_retried(person, monkeypatch):
    monkeypatch.setattr("apps.outbox.email_service.send",
                        lambda msg, mid, connection=None, **kw: SendResult(False, temporary=False,
                                                                     error_code="recipient_refused"))
    email = _queued(person)
    assert tasks.deliver_now(email.pk) == S.FAILED
    email.refresh_from_db()
    assert email.attempts == 1 and email.last_error == "recipient_refused"


def test_a_row_is_only_ever_sent_once(person, mailoutbox):
    email = _queued(person)
    assert tasks.deliver_now(email.pk) == S.ACCEPTED
    assert tasks.deliver_now(email.pk) == "skipped"
    assert len(mailoutbox) == 1


def test_accepted_is_not_called_delivered(person, mailoutbox):
    email = _queued(person)
    tasks.deliver_now(email.pk)
    email.refresh_from_db()
    assert email.status == S.ACCEPTED and email.delivered_at is None and email.accepted_at


def test_real_sending_waits_for_a_verified_mail_server(person, settings, monkeypatch, mailoutbox):
    settings.EMAIL_TEST_MODE = False
    email = _queued(person)
    assert tasks.deliver_now(email.pk) == S.BLOCKED
    email.refresh_from_db()
    assert email.last_error == "sending_disabled" and mailoutbox == []
    monkeypatch.setattr("apps.outbox.email_service.provider_verified", lambda: True)
    again = _queued(person, key="again")
    assert tasks.deliver_now(again.pk) == S.ACCEPTED  # an individual message reaches its one recipient
    assert [m.to for m in mailoutbox] == [[person.email]]


def test_suppressed_addresses_are_not_emailed(person, mailoutbox):
    email = _queued(person)
    Employee.objects.filter(pk=person.pk).update(email_status=Employee.EmailStatus.BOUNCED)
    assert tasks.deliver_now(email.pk) == S.BLOCKED
    assert mailoutbox == []


def test_daily_ceiling(person, settings, mailoutbox):
    settings.OUTBOX_DAILY_LIMIT = 1
    tasks.deliver_now(_queued(person, key="a").pk)
    assert tasks.deliver_now(_queued(person, key="b").pk) == S.BLOCKED
    assert OutboundEmail.objects.get(idempotency_key="b").last_error == "daily_cap"
    assert len(mailoutbox) == 1


def test_reply_to_is_configurable(person, settings, mailoutbox):
    settings.EMAIL_REPLY_TO = "help@example.test"
    tasks.deliver_now(_queued(person).pk)
    assert mailoutbox[0].reply_to == ["help@example.test"]


def test_stuck_rows_are_failed_not_resent(person):
    email = _queued(person)
    OutboundEmail.objects.filter(pk=email.pk).update(status=S.SENDING,
                                                     claimed_at=timezone.now() - timedelta(minutes=30))
    assert tasks.release_stale() == 1
    email.refresh_from_db()
    assert email.status == S.FAILED and email.last_error == "outcome_unknown"


def test_retention(person, settings):
    old = _queued(person, key="old")
    OutboundEmail.objects.filter(pk=old.pk).update(created_at=timezone.now() - timedelta(days=91))
    stale = Employee.objects.create(email="never.confirmed@example.com", source=Employee.Source.SELF)
    Employee.objects.filter(pk=stale.pk).update(created_at=timezone.now() - timedelta(days=8))
    fresh = Employee.objects.create(email="just.joined@example.com", source=Employee.Source.SELF)
    roster = Employee.objects.create(email="roster@example.com")
    Employee.objects.filter(pk=roster.pk).update(created_at=timezone.now() - timedelta(days=30))
    tasks.apply_retention()
    assert not OutboundEmail.objects.filter(pk=old.pk).exists()
    remaining = set(Employee.objects.values_list("email", flat=True))
    assert "never.confirmed@example.com" not in remaining
    assert {"just.joined@example.com", "roster@example.com", person.email} <= remaining


# ---- Postal webhooks -----------------------------------------------------------------------------------------


@pytest.fixture
def postal_key(settings):
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    pem = key.public_key().public_bytes(serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo)
    settings.POSTAL_WEBHOOK_PUBLIC_KEY = pem.decode()
    return key


def _post(client, key, body, signature=None):
    raw = json.dumps(body).encode()
    if signature is None:
        signature = base64.b64encode(key.sign(raw, padding.PKCS1v15(), hashes.SHA256())).decode()
    return client.post(reverse("postal_webhook"), data=raw, content_type="application/json",
                       HTTP_X_POSTAL_SIGNATURE_256=signature)


def _sent_row(person, mailoutbox):
    email = _queued(person)
    tasks.deliver_now(email.pk)
    email.refresh_from_db()
    return email


def _event(name, email, **payload):
    message = {"id": 42, "token": "abc", "message_id": email.message_id.strip("<>")}
    return {"event": name, "timestamp": 1.0, "uuid": f"uuid-{name}", "payload": {"message": message, **payload}}


def test_webhooks_need_a_valid_signature(client, person, postal_key, mailoutbox):
    email = _sent_row(person, mailoutbox)
    assert _post(client, postal_key, _event("MessageSent", email), signature="bm9wZQ==").status_code == 403
    assert _post(client, postal_key, _event("MessageSent", email), signature="").status_code == 403
    other = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    raw = json.dumps(_event("MessageSent", email)).encode()
    forged = base64.b64encode(other.sign(raw, padding.PKCS1v15(), hashes.SHA256())).decode()
    assert _post(client, postal_key, _event("MessageSent", email), signature=forged).status_code == 403
    email.refresh_from_db()
    assert email.status == S.ACCEPTED and not DeliveryEvent.objects.exists()


def test_webhooks_are_refused_until_configured(client, settings):
    settings.POSTAL_WEBHOOK_PUBLIC_KEY = ""
    response = client.post(reverse("postal_webhook"), data="{}", content_type="application/json")
    assert response.status_code == 503


def test_sent_event_marks_delivered_once(client, person, postal_key, mailoutbox):
    email = _sent_row(person, mailoutbox)
    assert _post(client, postal_key, _event("MessageSent", email, status="Sent")).status_code == 200
    assert _post(client, postal_key, _event("MessageSent", email, status="Sent")).status_code == 200  # retry
    email.refresh_from_db()
    assert email.status == S.DELIVERED and email.delivered_at and email.provider_id == "postal:42"
    assert DeliveryEvent.objects.count() == 1


def test_relay_to_the_test_mailbox_is_labelled_sandbox(client, person, postal_key, mailoutbox, settings):
    email = _sent_row(person, mailoutbox)
    OutboundEmail.objects.filter(pk=email.pk).update(sandbox=False)
    settings.POSTAL_RELAY_IS_SANDBOX = True
    _post(client, postal_key, _event("MessageSent", email))
    email.refresh_from_db()
    assert email.status == S.DELIVERED and email.sandbox


def test_delays_and_holds(client, person, postal_key, mailoutbox):
    email = _sent_row(person, mailoutbox)
    _post(client, postal_key, _event("MessageDelayed", email, details="Greylisted"))
    email.refresh_from_db()
    assert email.status == S.DELAYED and email.last_error_detail == "Greylisted"


def test_hard_failures_and_bounces_suppress_the_address(client, person, postal_key, mailoutbox):
    email = _sent_row(person, mailoutbox)
    _post(client, postal_key, _event("MessageBounced", email, bounce={"subject": "Mailbox unavailable"}))
    email.refresh_from_db()
    person.refresh_from_db()
    assert email.status == S.BOUNCED
    assert person.email_status == Employee.EmailStatus.BOUNCED and "Mailbox unavailable" in person.email_status_reason


def test_webhook_is_not_routed_on_the_public_api_instance(client, settings):
    settings.ROOT_URLCONF = "config.urls_api"
    assert client.post("/webhooks/postal/", data="{}", content_type="application/json").status_code == 404


# ---- Retired kinds -------------------------------------------------------------------------------------------


@pytest.mark.parametrize("kind", ["verify_code", "signin_code", "welcome", "certificate", "certificate_reissued",
                                  "certificate_link"])
def test_awareness_kinds_are_cancelled_not_sent(person, mailoutbox, monkeypatch, kind):
    """The awareness experience is gone: a row of one of its kinds (none can be made now) is cancelled, never sent."""
    monkeypatch.setattr(render, "build", REAL_BUILD)
    email = _queued(person, kind=kind)
    assert tasks.deliver_now(email.pk) == S.CANCELLED
    email.refresh_from_db()
    assert email.last_error == "kind_retired" and mailoutbox == []


def test_smtp_errors_are_classified(person, monkeypatch):
    class Refusing:
        def send_messages(self, messages):
            raise smtplib.SMTPRecipientsRefused({person.email: (550, b"no such user")})

    monkeypatch.setattr("apps.outbox.email_service.open_connection", lambda: Refusing())
    email = _queued(person)
    assert tasks.deliver_now(email.pk) == S.FAILED
    assert OutboundEmail.objects.get(pk=email.pk).last_error == "recipient_refused"
