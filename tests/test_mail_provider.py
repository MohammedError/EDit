"""The mail server check: real sending stays off until a code sent through the configured server is typed back.
Moved here from the retired campaigns tests; the check itself lives in apps/outbox/provider.py. Addresses are made up."""

import pytest
from django.core import mail
from django.urls import reverse
from django.utils import timezone

from apps.outbox import email_service, provider
from apps.outbox.models import ProviderVerification

pytestmark = pytest.mark.django_db


def code_in(message):
    return "".join(ch for ch in message.body if ch.isdigit())[:6]


def test_real_sending_is_off_until_the_server_is_verified(settings):
    settings.EMAIL_TEST_MODE = False
    assert not email_service.provider_verified() and not email_service.sending_allowed()


def test_the_code_flow_enables_real_sending_and_goes_only_to_the_operator(admin_user, settings):
    settings.EMAIL_TEST_MODE = False
    result = provider.start(admin_user)
    assert result.ok and [m.to for m in mail.outbox] == [[admin_user.email]]
    code = code_in(mail.outbox[-1])
    assert not provider.confirm(admin_user, "000000" if code != "000000" else "111111")
    assert provider.confirm(admin_user, code)
    assert email_service.provider_verified() and email_service.can_send_for_real()


def test_changing_the_server_settings_needs_a_new_check(admin_user, settings):
    settings.EMAIL_TEST_MODE = False
    ProviderVerification.objects.create(fingerprint=email_service.provider_fingerprint(), sent_to=admin_user.email,
                                        code_hash="x", created_by=admin_user, verified_at=timezone.now())
    assert email_service.provider_verified()
    settings.EMAIL_HOST = "smtp.other-provider.example"
    assert not email_service.provider_verified()


def test_five_wrong_codes_lock_the_check(admin_user, settings):
    settings.EMAIL_TEST_MODE = False
    provider.start(admin_user)
    code = code_in(mail.outbox[-1])
    wrong = "999999" if code != "999999" else "888888"
    for _ in range(5):
        provider.confirm(admin_user, wrong)
    assert not provider.confirm(admin_user, code)


def test_test_mode_has_nothing_to_verify(admin_user, settings):
    settings.EMAIL_TEST_MODE = True
    with pytest.raises(provider.TestModeOn):
        provider.start(admin_user)


def test_the_page_runs_the_check(admin_client, admin_user, settings):
    settings.EMAIL_TEST_MODE = False
    assert admin_client.post(reverse("manage:provider_status"), {"send_code": "1"}).status_code == 302
    code = code_in(mail.outbox[-1])
    admin_client.post(reverse("manage:provider_status"), {"code": code})
    assert email_service.provider_verified()
