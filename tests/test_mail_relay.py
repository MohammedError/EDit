"""The second sending route (Google Apps Script MailApp) and the Administrator's links that need no email."""

import hashlib
import hmac
import json

import pytest
from django.urls import reverse

from apps.accounts.models import User
from apps.core import mail_relay
from apps.outbox import email_service

KEY = "k" * 40


class FakeResponse:
    def __init__(self, status=200, body=None):
        self.status_code = status
        self._body = body

    def json(self):
        if self._body is None:
            raise ValueError("no json")
        return self._body


@pytest.fixture
def relay(settings, monkeypatch):
    settings.RELAY_URL = "https://script.google.com/macros/s/x/exec"
    settings.RELAY_KEY = KEY
    monkeypatch.setattr(mail_relay.time, "sleep", lambda s: None)
    calls = []

    def answer_with(*answers):
        queue = list(answers)

        def post(url, data, timeout, headers):
            envelope = json.loads(data)
            calls.append(envelope)
            item = queue.pop(0)
            if isinstance(item, Exception):
                raise item
            return item
        monkeypatch.setattr(mail_relay.requests, "post", post)
    return answer_with, calls


def _message(to="person@example.org"):
    rendered = email_service.RenderedEmail("Confirm", "Text", "<p>Text</p>", "en")
    msg, mid = email_service.build_message(rendered, to)
    email_service.attach_inline(msg, [("logo", b"\x89PNG")])
    return msg, mid


def test_requests_are_signed_over_the_exact_payload(relay):
    answer_with, calls = relay
    answer_with(FakeResponse(200, {"ok": True, "remaining": 99}))
    msg, mid = _message()
    assert mail_relay.AppsScriptBackend().send_messages([msg]) == 1
    envelope = calls[0]
    assert envelope["sig"] == hmac.new(KEY.encode(), envelope["payload"].encode(), hashlib.sha256).hexdigest()
    payload = json.loads(envelope["payload"])
    assert payload["to"] == "person@example.org" and payload["id"] == mid.strip("<>")
    assert payload["parts"][0]["cid"] == "logo" and payload["name"] == "EVES ARTS Academy"
    assert envelope["payload"].isascii()  # the script signs the same bytes


def test_a_timeout_is_retried_with_the_same_id_so_the_script_can_drop_the_repeat(relay):
    answer_with, calls = relay
    answer_with(mail_relay.requests.Timeout(), FakeResponse(200, {"ok": True, "duplicate": True}))
    msg, _ = _message()
    assert mail_relay.AppsScriptBackend().send_messages([msg]) == 1
    first, second = (json.loads(c["payload"]) for c in calls)
    assert first["id"] == second["id"]


def test_quota_and_bad_deployments_are_reported(relay):
    answer_with, _ = relay
    answer_with(FakeResponse(200, {"ok": False, "code": "quota"}))
    with pytest.raises(mail_relay.RelayError) as exc:
        mail_relay.AppsScriptBackend().send_messages([_message()[0]])
    assert exc.value.temporary and exc.value.code == "quota"
    answer_with(FakeResponse(200, None))  # a Google sign-in page instead of the script
    with pytest.raises(mail_relay.RelayError) as exc:
        mail_relay.AppsScriptBackend().send_messages([_message()[0]])
    assert exc.value.code == "deployment" and not exc.value.temporary


def test_the_relay_never_sends_to_a_list(relay):
    msg, _ = _message()
    msg.to = ["a@example.org", "b@example.org"]
    with pytest.raises(mail_relay.RelayError):
        mail_relay.relay_payload(msg)


def test_a_refusal_from_the_main_route_falls_over_to_the_second(settings, monkeypatch, relay):
    import smtplib

    answer_with, calls = relay
    answer_with(FakeResponse(200, {"ok": True, "remaining": 98}))
    settings.EMAIL_TEST_MODE = False
    settings.EMAIL_HOURLY_LIMIT = 0
    settings.EMAIL_FALLBACK_BACKEND = "apps.core.mail_relay.AppsScriptBackend"

    class Refusing:
        def send_messages(self, messages):
            raise smtplib.SMTPDataError(550, b"5.4.5 Daily user sending limit exceeded")

    monkeypatch.setattr(email_service, "open_connection", lambda: Refusing())
    msg, mid = _message()
    result = email_service.send(msg, mid)
    assert result.ok and len(calls) == 1


def test_an_ambiguous_failure_does_not_fall_over(settings, monkeypatch, relay):
    import socket

    answer_with, calls = relay
    settings.EMAIL_TEST_MODE = False
    settings.EMAIL_HOURLY_LIMIT = 0
    settings.EMAIL_FALLBACK_BACKEND = "apps.core.mail_relay.AppsScriptBackend"

    class TimingOut:
        def send_messages(self, messages):
            raise socket.timeout("timed out")  # the main server may already have the message

    monkeypatch.setattr(email_service, "open_connection", lambda: TimingOut())
    msg, mid = _message()
    result = email_service.send(msg, mid)
    assert not result.ok and calls == []


def test_no_second_route_leaves_the_verified_configuration_unchanged(settings):
    before = email_service.provider_fingerprint()
    settings.RELAY_URL = "https://script.google.com/macros/s/x/exec"
    assert email_service.provider_fingerprint() == before
    settings.EMAIL_FALLBACK_BACKEND = "apps.core.mail_relay.AppsScriptBackend"
    assert email_service.provider_fingerprint() != before


@pytest.mark.django_db
def test_the_administrator_can_hand_over_a_password_link_without_email(client):
    from apps.core.models import AuditLog

    admin = User.objects.create_superuser(email="root@example.org", password="Long-enough-1")
    person = User.objects.create_user(email="person@example.org", password="Long-enough-2", is_active=True)
    client.force_login(admin)
    url = reverse("admin:accounts_user_changelist")
    response = client.post(url, {"action": "issue_reset_link", "_selected_action": [person.pk]})
    assert response.status_code == 200 and "no-store" in response["Cache-Control"]
    assert "/reset/" in response.content.decode() or "password" in response.content.decode().lower()
    log = AuditLog.objects.get(action="auth.reset_link_issued_by_admin")
    assert "token" not in json.dumps(log.details or {})
    # never for the Administrator and never for two people at once
    response = client.post(url, {"action": "issue_reset_link", "_selected_action": [admin.pk]})
    assert response.status_code == 302
    response = client.post(url, {"action": "issue_reset_link", "_selected_action": [admin.pk, person.pk]})
    assert response.status_code == 302


@pytest.mark.django_db
def test_the_administrator_can_hand_over_a_confirmation_link_without_email(client):
    from apps.accounts.models import EmailVerification

    admin = User.objects.create_superuser(email="root@example.org", password="Long-enough-1")
    waiting = User.objects.create_user(email="new@example.org", password="Long-enough-2", is_active=False)
    client.force_login(admin)
    response = client.post(reverse("admin:accounts_user_changelist"),
                           {"action": "issue_confirmation_link", "_selected_action": [waiting.pk]})
    assert response.status_code == 200
    assert EmailVerification.objects.filter(user=waiting, used_at=None, revoked_at=None).count() == 1
    assert "/verify" in response.content.decode() or "confirm" in response.content.decode().lower()


def test_the_day_limit_keeps_sending_inside_the_free_plan(settings):
    from django.core import mail as django_mail
    from django.core.cache import cache

    cache.clear()
    settings.EMAIL_TEST_MODE = False
    settings.EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
    settings.EMAIL_HOURLY_LIMIT = 0
    settings.EMAIL_DAILY_LIMIT = 2
    results = [email_service.send(*_message()) for _ in range(3)]
    assert [r.ok for r in results] == [True, True, False] and results[-1].error_code == "paced"
    assert len(django_mail.outbox) == 2


def test_one_sender_name_when_configured(settings):
    settings.DEFAULT_FROM_EMAIL = "sender@example.org"
    settings.EMAIL_SENDER_NAME = "EVE'S ARTS Academy"
    assert email_service.sender("ar") == email_service.sender("en") == "EVE'S ARTS Academy <sender@example.org>"


def test_every_message_carries_the_reply_address(settings):
    settings.EMAIL_REPLY_TO = "replies@example.org"
    msg, _ = _message()
    assert msg.reply_to == ["replies@example.org"]
    settings.EMAIL_REPLY_TO = ""
    assert _message()[0].reply_to == []
