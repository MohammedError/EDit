"""The certificate is emailed to its holder (PDF attached) once, after it is issued or reissued."""

import pytest

from apps.awareness import services
from apps.awareness.models import AwarenessCertificate
from apps.outbox.models import OutboundEmail
from tests.conftest import make_user
from tests.outbox_helpers import deliver_certificate_email
from tests.test_awareness_api import _fresh_cache, answer_all, api, complete_scenes, sign_in  # noqa: F401

pytestmark = pytest.mark.django_db


@pytest.fixture
def passed(client, employee, django_capture_on_commit_callbacks):
    token = sign_in(client, employee, name="Sara Khalid", language="en")
    complete_scenes(client, token)
    answer_all(client, token)
    with django_capture_on_commit_callbacks(execute=True):
        assert api(client, "submit", token=token).status_code == 200
    return AwarenessCertificate.objects.get(participation__employee=employee)


@pytest.fixture
def employee(db):
    from apps.people.models import Employee

    return Employee.objects.create(full_name="Sara Khalid", email="sara@example.test")


def test_issuing_queues_the_email_after_commit(passed, queued_emails):
    email = OutboundEmail.objects.get(kind=OutboundEmail.Kind.CERTIFICATE)
    assert email.certificate == passed and email.pk in queued_emails


def test_certificate_email_has_the_pdf_and_the_links(passed, mailoutbox, settings):
    settings.AWARENESS_FRONTEND_URL = "https://example.test/EDit/"
    settings.CERTIFICATE_VERIFY_BASE_URL = "https://example.test/EDit/verify/"
    assert deliver_certificate_email(passed.pk) == "accepted"
    assert len(mailoutbox) == 1
    message = mailoutbox[0]
    assert message.to == ["sara@example.test"]
    assert message.subject == f"Certificate {passed.public_id}: you completed Five Pauses"
    assert "https://example.test/EDit/#/download/" in message.body
    assert "example.test/EDit/verify" in message.body
    assert "{" not in message.body
    (name, content, mimetype), = message.attachments
    assert name == f"certificate-{passed.public_id}-en.pdf" and mimetype == "application/pdf"
    assert content[:5] == b"%PDF-"
    passed.refresh_from_db()
    assert passed.emailed_at is not None


def test_certificate_is_emailed_only_once(passed, mailoutbox):
    deliver_certificate_email(passed.pk)
    assert deliver_certificate_email(passed.pk) == "skipped"
    services._email_certificate_on_commit(passed)  # the same event again: idempotent, no second row
    assert OutboundEmail.objects.filter(certificate=passed).count() == 1
    assert len(mailoutbox) == 1


def test_arabic_certificate_email(client, employee, mailoutbox, django_capture_on_commit_callbacks):
    token = sign_in(client, employee, name="سارة خالد", language="ar")
    complete_scenes(client, token)
    answer_all(client, token)
    api(client, "submit", token=token)
    cert = AwarenessCertificate.objects.get(participation__employee=employee)
    deliver_certificate_email(cert.pk)
    assert mailoutbox[0].subject == f"الشهادة {cert.public_id}: أتممت «خمس وقفات»"
    assert mailoutbox[0].attachments[0][0].endswith("-ar.pdf")


def test_revoked_certificates_are_not_emailed(passed, mailoutbox):
    admin = make_user("admin@example.test", is_staff=True)
    services.revoke_certificate(passed, actor=admin, reason="test")
    assert deliver_certificate_email(passed.pk) == "cancelled"
    assert mailoutbox == []


def test_reissue_emails_the_new_certificate(passed, queued_emails, mailoutbox, django_capture_on_commit_callbacks):
    admin = make_user("admin@example.test", is_staff=True)
    with django_capture_on_commit_callbacks(execute=True):
        new = services.reissue_certificate(passed, actor=admin, reason="name fix", holder_name="Sara K. Khalid")
    email = OutboundEmail.objects.get(certificate=new)
    assert email.kind == OutboundEmail.Kind.CERTIFICATE_REISSUED and queued_emails[-1] == email.pk
    assert deliver_certificate_email(new.pk) == "accepted"
    assert passed.public_id in mailoutbox[-1].body and new.public_id in mailoutbox[-1].subject


def test_no_certificate_email_when_sending_is_blocked(passed, mailoutbox, settings):
    settings.EMAIL_TEST_MODE = False  # and no verified provider
    assert deliver_certificate_email(passed.pk) == "blocked"
    assert mailoutbox == []
