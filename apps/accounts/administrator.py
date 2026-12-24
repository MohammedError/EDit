"""The one Administrator: activation invitation, own username, own sign-in page, own recovery.

- `manage.py invite_administrator --email <address>` sets the existing Administrator's address and sends one activation
  link. Nobody becomes Administrator through it: it only ever acts on the one superuser that already exists.
- The link is a 256-bit random token. Only its SHA-256 hash is stored. It lasts INVITE_TTL (activation) or
  RECOVER_TTL (recovery), works once, and a newer link revokes the older ones. Opening it changes nothing; submitting
  the form (a POST with the CSRF token) uses it.
- Through it the Administrator chooses their own username and password. No password is ever generated or emailed.
- Recovery starts on the administrator page with the username or the address. The page answers the same whatever is
  typed, and is rate limited per network address. The email carries a six-digit code (apps/accounts/codes.py), typed
  on the next page with the new password, never a link: the mail provider routes every link through its click
  tracker, which failed on 24 December 2026. The code lasts RECOVER_TTL and works once; the three newest stay good
  together and 5 wrong tries in all cancel them (apps/accounts/codes.py).
- Every step is in the audit log (never the token or the password), and the Administrator's address receives a short
  security notice whenever the username or password is set.
"""

import hashlib
import re
import secrets
from datetime import timedelta

from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from apps.core import audit, ratelimit

from .models import AdminLink, User

INVITE_TTL = timedelta(hours=24)
RECOVER_TTL = timedelta(minutes=30)
RECOVER_PER_IP = ratelimit.Limit(5, 3600)
LINK_FAILURES = ratelimit.Limit(20, 600)
USERNAME = re.compile(r"^[a-z0-9][a-z0-9._-]{2,31}$")


def _hash(value):
    return hashlib.sha256(value.encode()).hexdigest()


def administrator():
    return User.objects.filter(is_superuser=True).first()


def _issue(user, purpose):
    now = timezone.now()
    AdminLink.objects.filter(user=user, used_at=None, revoked_at=None).update(revoked_at=now)
    token = secrets.token_urlsafe(32)
    AdminLink.objects.create(user=user, purpose=purpose, token_hash=_hash(token),
                             expires_at=now + (INVITE_TTL if purpose == AdminLink.Purpose.ACTIVATE else RECOVER_TTL))
    return token


def invite(email):
    """Point the existing Administrator at `email` and send the activation invitation. Returns the send result."""
    from .tasks import send_admin_link

    user = administrator()
    if user is None:
        raise ValueError("There is no Administrator; create one with manage.py create_administrator")
    email = (email or "").strip().lower()
    if not email or "@" not in email:
        raise ValueError("A valid email address is needed")
    if User.objects.filter(email=email).exclude(pk=user.pk).exists():
        raise ValueError("Another account already uses that address")
    with transaction.atomic():
        if user.email != email:
            user.email = email
            user.save(update_fields=["email"])
        token = _issue(user, AdminLink.Purpose.ACTIVATE)
    audit.record("admin.invitation_sent", actor=None, target=user, details={"expires_hours": int(INVITE_TTL.total_seconds() // 3600)})
    return send_admin_link(user.pk, token, AdminLink.Purpose.ACTIVATE)


def _issue_code(user):
    from . import codes

    now = timezone.now()
    open_links = AdminLink.objects.filter(user=user, used_at=None, revoked_at=None)
    open_links.filter(code_hash="").update(revoked_at=now)  # an older invitation or recovery link stops working
    codes.make_room(open_links.exclude(code_hash="").filter(expires_at__gt=now), now)
    code, salt = codes.new(), codes.salt()
    AdminLink.objects.create(user=user, purpose=AdminLink.Purpose.RECOVER, token_hash=salt,
                             code_hash=codes.digest(salt, code), expires_at=now + RECOVER_TTL)
    return code


def request_recovery(identifier, ip):
    """Send a recovery code if `identifier` is the Administrator's username or address. Same outcome either way: the
    email goes from the worker, so the page takes the same time whether or not it matched."""
    from .tasks import send_admin_code_later

    if ratelimit.hit(f"admin-recover:{ip}", RECOVER_PER_IP):
        return False
    identifier = (identifier or "").strip().lower()
    user = administrator()
    if not identifier or user is None or not user.is_active or identifier not in {user.email, user.admin_username or ""}:
        audit.record("admin.recovery_unknown", details={})
        return False
    code = _issue_code(user)
    audit.record("admin.recovery_sent", target=user, details={})
    send_admin_code_later.delay(user.pk, code)
    return True


def check(token):
    """The link's state without using it: ("ok", link) or ("expired" | "used" | "invalid", None)."""
    link = AdminLink.objects.select_related("user").filter(token_hash=_hash(token or ""), code_hash="").first()
    if link is None:
        return "invalid", None
    if link.used_at or link.revoked_at:
        return "used", None
    if link.expires_at <= timezone.now() or not link.user.is_superuser or not link.user.is_active:
        return "expired", None
    return "ok", link


def complete(token, *, username, password, password_again, ip):
    """Use the link: set the username (activation) and the password. Returns (user, errors)."""
    if ratelimit.blocked(f"admin-link-fail:{ip}", LINK_FAILURES):
        return None, ["limited"]
    state, link = check(token)
    if link is None:
        ratelimit.hit(f"admin-link-fail:{ip}", LINK_FAILURES)
        return None, [state]
    return _finish(link, username=username, password=password, password_again=password_again)


def complete_code(code, *, password, password_again, ip):
    """Use the recovery code: set a new password. Returns (user, errors); errors start with "wrong" or "limited" when
    the code itself failed. A code that is right but comes with a weak password is not used up."""
    from . import codes

    if ratelimit.blocked(f"admin-link-fail:{ip}", LINK_FAILURES):
        return None, ["limited"]
    now = timezone.now()
    user = administrator()
    with transaction.atomic():
        live = (AdminLink.objects.select_related("user")
                .filter(user=user, purpose=AdminLink.Purpose.RECOVER, used_at=None, revoked_at=None, expires_at__gt=now)
                .exclude(code_hash="")) if user is not None and user.is_active else None
        link, rows = codes.find(live, code) if live is not None else (None, [])
        if link is None:
            ratelimit.hit(f"admin-link-fail:{ip}", LINK_FAILURES)
            if rows:
                codes.count_wrong(rows, now)
            audit.record("admin.recovery_code_failed", details={})
            return None, ["wrong"]
    return _finish(link, username="", password=password, password_again=password_again)


def _finish(link, *, username, password, password_again):
    """Check the new details and use the link or code. Returns (user, errors)."""
    from .tasks import send_admin_notice

    user = link.user
    errors = []
    if link.purpose == AdminLink.Purpose.ACTIVATE:
        username = (username or "").strip().lower()
        if not USERNAME.match(username):
            errors.append("username_format")
        elif User.objects.filter(admin_username=username).exclude(pk=user.pk).exists() or username == user.email.split("@")[0]:
            errors.append("username_taken")
    if password_again and password != password_again:
        errors.append("password_mismatch")
    else:
        try:
            validate_password(password, user)
        except ValidationError as exc:
            errors += list(exc.messages) or ["password_weak"]  # the codes of the rules it misses
    if errors:
        return None, errors
    with transaction.atomic():
        fresh = AdminLink.objects.select_for_update().get(pk=link.pk)
        if fresh.used_at or fresh.revoked_at or fresh.expires_at <= timezone.now():
            return None, ["used"]
        fresh.used_at = timezone.now()
        fresh.save(update_fields=["used_at"])
        AdminLink.objects.filter(user=user, used_at=None, revoked_at=None).update(revoked_at=timezone.now())
        if link.purpose == AdminLink.Purpose.ACTIVATE:
            user.admin_username = username
        user.set_password(password)
        user.save()
    audit.record("admin.activated" if link.purpose == AdminLink.Purpose.ACTIVATE else "admin.password_reset", target=user, details={})
    send_admin_notice.delay(user.pk, link.purpose)
    return user, []
