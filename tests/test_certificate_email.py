"""The certificate is emailed to its holder (PDF attached) once, after it is issued or reissued."""

import pytest

from apps.awareness import services, tasks
from apps.awareness.models import AwarenessCertificate
from tests.conftest import make_user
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


def test_issuing_queues_the_email_after_commit(passed, queued_certificate_emails):
    assert queued_certificate_emails == [passed.pk]


def test_certificate_email_has_the_pdf_and_the_links(passed, mailoutbox, settings):
    settings.AWARENESS_FRONTEND_URL = "https://example.test/EDit/"
    assert tasks.deliver_certificate_email(passed.pk) == "sent"
    assert len(mailoutbox) == 1
    message = mailoutbox[0]
    assert message.to == ["sara@example.test"]
    assert passed.public_id in message.subject or passed.public_id in message.body
    assert "https://example.test/EDit/" in message.body
    assert f"id={passed.public_id}" in message.body
    (name, content, mimetype), = message.attachments
    assert name == f"certificate-{passed.public_id}-en.pdf" and mimetype == "application/pdf"
    assert content[:5] == b"%PDF-"
    passed.refresh_from_db()
    assert passed.emailed_at is not None


def test_certificate_is_emailed_only_once(passed, mailoutbox):
    tasks.deliver_certificate_email(passed.pk)
    assert tasks.deliver_certificate_email(passed.pk) == "skipped"
    assert len(mailoutbox) == 1


def test_arabic_certificate_email(client, employee, mailoutbox, django_capture_on_commit_callbacks):
    token = sign_in(client, employee, name="سارة خالد", language="ar")
    complete_scenes(client, token)
    answer_all(client, token)
    api(client, "submit", token=token)
    cert = AwarenessCertificate.objects.get(participation__employee=employee)
    tasks.deliver_certificate_email(cert.pk)
    assert "شهادتك" in mailoutbox[0].subject
    assert mailoutbox[0].attachments[0][0].endswith("-ar.pdf")


def test_revoked_certificates_are_not_emailed(passed, mailoutbox):
    admin = make_user("admin@example.test", is_staff=True)
    services.revoke_certificate(passed, actor=admin, reason="test")
    assert tasks.deliver_certificate_email(passed.pk) == "skipped"
    assert mailoutbox == []


def test_reissue_emails_the_new_certificate(passed, queued_certificate_emails, django_capture_on_commit_callbacks):
    admin = make_user("admin@example.test", is_staff=True)
    with django_capture_on_commit_callbacks(execute=True):
        new = services.reissue_certificate(passed, actor=admin, reason="name fix", holder_name="Sara K. Khalid")
    assert queued_certificate_emails[-1] == new.pk


def test_no_certificate_email_when_sending_is_blocked(passed, mailoutbox, settings):
    settings.EMAIL_TEST_MODE = False  # and no verified provider
    assert tasks.deliver_certificate_email(passed.pk) == "failed"
    assert mailoutbox == []
