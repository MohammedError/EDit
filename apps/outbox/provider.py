"""Proving that the configured mail server really delivers: a six digit code goes to the signed in administrator's own
inbox, and real sending is enabled only once that code is typed back."""

import secrets
from datetime import timedelta

from django.conf import settings
from django.contrib.auth.hashers import check_password, make_password
from django.utils import timezone, translation
from django.utils.html import escape, linebreaks

from apps.core import audit

from . import email_service
from .models import ProviderVerification


class TestModeOn(Exception):
    """Test mode keeps every message on this computer, so there is nothing real to verify."""


def start(user, request=None):
    if settings.EMAIL_TEST_MODE:
        raise TestModeOn
    code = f"{secrets.randbelow(10**6):06d}"
    with translation.override(user.preferred_language):
        from django.utils.translation import gettext as _

        subject = _("EVES ARTS Academy: email provider verification code")
        text = _("Your verification code is: %(code)s\n\nEnter it on the email provider page to enable real sending.") % {"code": code}
    rendered = email_service.RenderedEmail(subject=subject, text=text, html=linebreaks(escape(text)), language=user.preferred_language)
    email, message_id = email_service.build_message(rendered, user.email)
    result = email_service.send(email, message_id)  # to the signed in operator's own address only
    if result.ok:
        ProviderVerification.objects.create(
            fingerprint=email_service.provider_fingerprint(), sent_to=user.email,
            code_hash=make_password(code), created_by=user,
        )
    audit.record("email_provider.verification_sent", request=request, actor=user, details={"ok": result.ok, "error": result.error_code})
    return result


def confirm(user, code, request=None):
    pending = ProviderVerification.objects.filter(
        created_by=user, fingerprint=email_service.provider_fingerprint(), verified_at__isnull=True,
        created_at__gte=timezone.now() - timedelta(minutes=30),
    ).first()
    if pending is None or pending.failed_attempts >= 5:
        return False
    if check_password((code or "").strip(), pending.code_hash):
        pending.verified_at = timezone.now()
        pending.save(update_fields=["verified_at"])
        audit.record("email_provider.verified", request=request, actor=user)
        return True
    pending.failed_attempts += 1
    pending.save(update_fields=["failed_attempts"])
    audit.record("email_provider.verification_failed", request=request, actor=user)
    return False
