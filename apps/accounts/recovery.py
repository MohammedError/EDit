"""Choosing a new password with a code sent to the account's own address.

- The email carries a six-digit code (apps/accounts/codes.py), typed on the page shown after asking, together with the
  new password. Only an HMAC of the code is stored; it lasts 30 minutes, works once, a newer one cancels it, and 5 wrong
  tries cancel it too. A code that is right but comes with a password that misses the rules is not used up.
- Email never carries a link: the mail provider routes every link through its click tracker, which failed on
  24 December 2026. The Administrator can still hand someone a reset link directly (accounts admin action): Django's
  signed token, tied to the current password hash, so it stops working once the password changes.
- The page says the same thing for every address, known or not.
- At most one request a minute per address, 5 an hour per address and 20 an hour per network address; wrong codes and
  failed links are counted per network address and stopped after 20 in 10 minutes.
- The Administrator's password is never reset by email: email alone must not open the account with every permission.
  It is set on the server with the create_administrator command.
- Every step is in the audit log, never the token or the password.
"""

import hashlib
from datetime import timedelta

from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.tokens import default_token_generator
from django.core.exceptions import ValidationError
from django.db import transaction
from django.urls import reverse
from django.utils import timezone
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode

from apps.core import audit, ratelimit

from .models import EmailVerification, User
from .roles import has_management_access

CODE_TTL = timedelta(minutes=30)

COOLDOWN = 60  # seconds
PER_EMAIL = ratelimit.Limit(5, 3600)
PER_IP = ratelimit.Limit(20, 3600)
FAILURES = ratelimit.Limit(20, 600)


def _hash(value):
    return hashlib.sha256(value.encode()).hexdigest()


def link_for(user):
    """A reset link for the Administrator to hand over directly (accounts admin action). Never emailed."""
    from apps.core.site import site_url

    uid = urlsafe_base64_encode(force_bytes(user.pk))
    return site_url() + reverse("password_reset_confirm", args=[uid, default_token_generator.make_token(user)])


def may_reset(user):
    return user is not None and user.is_active and user.has_usable_password() and not (user.is_superuser or has_management_access(user))


def request(email, *, ip):
    """Send a code if the address has an account that may use one. Returns True when one was sent (tests only)."""
    from .tasks import send_password_reset

    email = (email or "").strip().lower()
    if ratelimit.remaining_cooldown(f"reset:cooldown:{_hash(email)}", COOLDOWN):
        return False
    if ratelimit.hit(f"reset:ip:{ip}", PER_IP) or ratelimit.hit(f"reset:email:{_hash(email)}", PER_EMAIL):
        return False
    user = User.objects.filter(email__iexact=email).first()
    if not may_reset(user):
        audit.record("auth.password_reset_refused", details={"email_hash": _hash(email)[:16]})
        return False
    send_password_reset.delay(user.pk)
    audit.record("auth.password_reset_requested", actor=user)
    return True


def user_for(uidb64, token, *, ip):
    """The account a link belongs to while it is still good, or None (counted as a failure)."""
    if ratelimit.blocked(f"reset:fail:{ip}", FAILURES):
        return None
    try:
        user = User.objects.get(pk=force_str(urlsafe_base64_decode(uidb64)))
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None
    if may_reset(user) and default_token_generator.check_token(user, token):
        return user
    ratelimit.hit(f"reset:fail:{ip}", FAILURES)
    return None


def set_password(user, password, again=None):
    """Returns a list of problems; empty when the new password is saved (and every older link stops working). A second
    copy is compared only when one was sent: the page itself has one field with a show button."""
    if again is not None and password != again:
        return ["mismatch"]
    try:
        validate_password(password, user)
    except ValidationError as exc:
        return list(exc.messages)
    user.set_password(password)
    user.save(update_fields=["password"])
    audit.record("auth.password_reset", actor=user)
    return []


def _open_codes(user):
    return EmailVerification.objects.filter(user=user, purpose=EmailVerification.Purpose.RESET, used_at=None, revoked_at=None)


def issue_code(user):
    """A new code for the reset email. Older codes stop working. Returns the code, which is never stored."""
    from . import codes

    code, salt, now = codes.new(), codes.salt(), timezone.now()
    _open_codes(user).update(revoked_at=now)
    EmailVerification.objects.create(user=user, purpose=EmailVerification.Purpose.RESET, token_hash=salt,
                                     code_hash=codes.digest(salt, code), expires_at=now + CODE_TTL)
    return code


@transaction.atomic
def reset_with_code(email, code, password, again=None, *, ip):
    """Check the code, then save the new password. Returns (user or None, "wrong" | "limited" | "", password problems).
    A wrong address, a wrong code, an old or used code all read "wrong"."""
    from . import codes

    if ratelimit.blocked(f"reset:fail:{ip}", FAILURES):
        return None, "limited", []
    now = timezone.now()
    email = (email or "").strip().lower()
    found = (EmailVerification.objects.select_for_update().select_related("user")
             .filter(user__email__iexact=email, purpose=EmailVerification.Purpose.RESET, used_at=None, revoked_at=None,
                     expires_at__gt=now)
             .exclude(code_hash="").order_by("-created_at").first()) if email else None
    if found is None or not may_reset(found.user) or not codes.matches(found, code):
        ratelimit.hit(f"reset:fail:{ip}", FAILURES)
        if found is not None:
            codes.count_wrong(found, now)
        audit.record("auth.password_reset_failed", details={}, actor=found.user if found else None)
        return None, "wrong", []
    problems = set_password(found.user, password, again)
    if problems:
        return None, "", problems  # the code stays good: only the password needs another try
    found.used_at = now
    found.save(update_fields=["used_at"])
    _open_codes(found.user).update(revoked_at=now)
    return found.user, "", []
