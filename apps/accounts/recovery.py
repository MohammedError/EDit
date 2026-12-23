"""Choosing a new password through a link sent to the account's own address.

- The link carries Django's password reset token: signed with the secret key, tied to the current password hash and the
  last sign in, so it stops working once the password changes (single use) and after PASSWORD_RESET_TIMEOUT.
- Nothing is stored for it; the page says the same thing for every address, known or not.
- At most one request a minute per address, 5 an hour per address and 20 an hour per network address; failed attempts to
  use a link are counted per network address and stopped after 20 in 10 minutes.
- Opening the link changes nothing; only submitting a new password does. Other links stop working at once.
- The Administrator's password is never reset by email: email alone must not open the account with every permission.
  It is set on the server with the create_administrator command.
- Every step is in the audit log, never the token or the password.
"""

import hashlib

from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.tokens import default_token_generator
from django.core.exceptions import ValidationError
from django.urls import reverse
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode

from apps.core import audit, ratelimit

from .models import User
from .roles import has_management_access

COOLDOWN = 60  # seconds
PER_EMAIL = ratelimit.Limit(5, 3600)
PER_IP = ratelimit.Limit(20, 3600)
FAILURES = ratelimit.Limit(20, 600)


def _hash(value):
    return hashlib.sha256(value.encode()).hexdigest()


def link_for(user):
    from apps.core.site import site_url

    uid = urlsafe_base64_encode(force_bytes(user.pk))
    return site_url() + reverse("password_reset_confirm", args=[uid, default_token_generator.make_token(user)])


def may_reset(user):
    return user is not None and user.is_active and user.has_usable_password() and not (user.is_superuser or has_management_access(user))


def request(email, *, ip):
    """Send a link if the address has an account that may use one. Returns True when one was sent (tests only)."""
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
