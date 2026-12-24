from celery import shared_task

from . import magic_link


@shared_task(ignore_result=True)
def request_sign_in_link(email, ip, next_url=""):
    # Runs in the background so the web response takes the same time for known and unknown addresses.
    magic_link.request_link(email, ip=ip, next_url=next_url)


def _send(user, kind, url="", code=""):
    """One account message, written in the person's language, sent now through the configured mail server.
    It may carry a secret code: never stored, so this goes out directly rather than through the outbox. A message with
    a code has no link at all (the mail provider routes links through its click tracker, see apps/accounts/codes.py)."""
    from apps.outbox import email_service
    from apps.courses import mail

    # The Administrator's messages are addressed to the role, not to a name.
    name = "" if kind.startswith("admin_") or not user.full_name else user.get_short_name()
    rendered, _ = mail.compose(kind, user.preferred_language, name=name, url=url, code=code)
    email, message_id = email_service.build_message(rendered, user.email)
    return email_service.send(email, message_id)


@shared_task(ignore_result=True)
def send_verification(user_id, again=False):
    from apps.core import audit

    from . import registration
    from .models import User

    user = User.objects.filter(pk=user_id, is_active=False).first()
    if user is None:
        return
    result = _send(user, "account_verify_again" if again else "account_verify", code=registration.issue_code(user))
    audit.record("auth.verification_sent", actor=user, details={"again": again, "sent": bool(result.ok), "error": result.error_code or ""})


@shared_task(ignore_result=True)
def send_account_exists(user_id):
    from django.urls import reverse

    from .models import User

    user = User.objects.filter(pk=user_id).first()
    if user is not None:
        from apps.core.site import public_url

        _send(user, "account_exists", public_url(reverse("login")))


@shared_task(ignore_result=True)
def send_account_ready(user_id):
    from django.urls import reverse

    from .models import User

    from django.core.cache import cache

    from apps.core import audit
    from apps.core.models import AuditLog

    user = User.objects.filter(pk=user_id, is_active=True).first()
    if user is None:
        return
    # Once per account, ever: a retried task or a second confirmation never sends a second welcome.
    if not cache.add(f"welcome-sent:{user.pk}", 1, 600) or AuditLog.objects.filter(
            action="auth.welcome_sent", target_id=str(user.pk)).exists():
        return
    from apps.core.site import public_url

    result = _send(user, "account_ready", public_url(reverse("learn:home")))
    if result.ok:
        audit.record("auth.welcome_sent", target=user)
    else:
        cache.delete(f"welcome-sent:{user.pk}")


@shared_task(ignore_result=True)
def send_password_reset(user_id):
    from . import recovery
    from .models import User

    user = User.objects.filter(pk=user_id).first()
    if recovery.may_reset(user):
        _send(user, "password_reset", code=recovery.issue_code(user))


@shared_task(ignore_result=True)
def send_password_changed(user_id):
    """After a reset: tells the owner, so a change they did not make never goes unnoticed."""
    from django.urls import reverse

    from .models import User

    user = User.objects.filter(pk=user_id, is_active=True).first()
    if user is not None:
        from apps.core.site import public_url

        _send(user, "password_changed", public_url(reverse("login")))


def send_admin_link(user_id, token, purpose):
    """The Administrator's activation invitation or recovery link, to their address only. The token is never stored."""
    from django.urls import reverse

    from apps.core.site import site_url

    from .models import AdminLink, User

    user = User.objects.filter(pk=user_id, is_superuser=True).first()
    if user is None:
        return None
    kind = "admin_invite" if purpose == AdminLink.Purpose.ACTIVATE else "admin_recover"
    return _send(user, kind, site_url() + reverse("admin_activate", args=[token]))


@shared_task(ignore_result=True)
def send_admin_code_later(user_id, code):
    """The Administrator's recovery code, to their address only. The code is never stored."""
    from .models import User

    user = User.objects.filter(pk=user_id, is_superuser=True).first()
    if user is not None:
        _send(user, "admin_recover", code=code)


@shared_task(ignore_result=True)
def send_admin_notice(user_id, purpose):
    """A security notice to the Administrator's address after the username or password was set."""
    from django.urls import reverse

    from apps.core.site import site_url

    from .models import AdminLink, User

    user = User.objects.filter(pk=user_id, is_superuser=True).first()
    if user is not None:
        _send(user, "admin_activated" if purpose == AdminLink.Purpose.ACTIVATE else "admin_password_changed",
              site_url() + reverse("admin_sign_in"))
