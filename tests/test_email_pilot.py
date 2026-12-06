"""Pilot mode: with EMAIL_PILOT_RECIPIENTS set, real email reaches only the allowed test mailboxes."""

import pytest
from django.core import mail
from django.core.mail import EmailMultiAlternatives

from apps.campaigns import email_service


@pytest.fixture
def real_sending(settings):
    settings.EMAIL_TEST_MODE = False
    settings.EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
    settings.EMAIL_PILOT_RECIPIENTS = ["pilot@example.test", "@qa.example.test"]
    return settings


def _send(to):
    message = EmailMultiAlternatives("Subject", "Body", "from@example.test", [to])
    return email_service.send(message, "<id@example.test>")


@pytest.mark.parametrize("address", ["pilot@example.test", "PILOT@example.test", "anyone@qa.example.test"])
def test_allowed_recipients_get_real_email(real_sending, address):
    assert _send(address).ok
    assert len(mail.outbox) == 1


@pytest.mark.parametrize("address", ["employee@example.test", "pilot@example.test.evil", "x@notqa.example.test"])
def test_everyone_else_is_refused_before_the_provider(real_sending, address):
    result = _send(address)
    assert not result.ok and not result.temporary
    assert result.error_code == "pilot_blocked"
    assert mail.outbox == []


def test_no_list_means_normal_sending(real_sending):
    real_sending.EMAIL_PILOT_RECIPIENTS = []
    assert _send("employee@example.test").ok


def test_test_mode_ignores_the_list(real_sending):
    """Test mode already keeps every message in the sandbox; the pilot list only guards real sending."""
    real_sending.EMAIL_TEST_MODE = True
    real_sending.EMAIL_TEST_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
    assert _send("employee@example.test").ok
