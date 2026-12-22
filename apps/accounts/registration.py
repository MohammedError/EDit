"""Anyone creates their own Academy account with an address they own, and proves it is theirs.

Who may sign up: anyone, with any personal or work address. There is no roster check and no company domain. The account
is created switched off and becomes an ordinary employee account the moment the address is confirmed: no administrator
approval, no management role, ever. Exactly one Administrator exists and nobody can register as one or become one here.

Someone the company already added to its list who registers with that same address is joined to their record. Someone
the company switched off stays switched off.

The page says the same thing for every address, so nobody can learn from it whether an address already has an account.

The confirmation link:
- a 256-bit random token; only its SHA-256 hash is stored, the token itself exists only in the email;
- valid for 30 minutes, usable once, and a new link revokes the older ones;
- at most one new link a minute per address, 5 an hour per address and 20 an hour per network address;
- opening the link changes nothing (mail scanners open links); confirming it (a POST) switches the account on;
- failed confirmations are counted per network address and stopped after 20 in 10 minutes;
- every step is in the audit log, never the token or the password.
"""

import hashlib
import secrets
from datetime import timedelta

from django.contrib.auth.password_validation import validate_password
from django.db import transaction
from django.utils import timezone

from apps.core import audit, ratelimit

from .models import EmailVerification, User
from .roles import has_management_access

TOKEN_TTL = timedelta(minutes=30)
RESEND_COOLDOWN = 60  # seconds
PER_EMAIL = ratelimit.Limit(5, 3600)
PER_IP = ratelimit.Limit(20, 3600)
CONFIRM_FAILURES = ratelimit.Limit(20, 600)
NAME_MAX = 200


def _hash(value):
    return hashlib.sha256(value.encode()).hexdigest()


def _record(email):
    """The company's own entry for this address, if it has one (added by an administrator or registered before)."""
    from apps.people.models import Employee

    return Employee.objects.filter(email__iexact=email, source__in=Employee.ACADEMY_SOURCES).select_related("user").first()


def _switched_off(employee):
    """The company has said this person may not use the Academy."""
    from apps.people.models import Employee

    return employee is not None and (employee.account_status == Employee.AccountStatus.DISABLED
                                     or employee.employment_status != Employee.EmploymentStatus.ACTIVE)


def _plain_employee(user):
    """An account that is an ordinary employee and nothing more: never staff, never the Administrator, no roles."""
    return not (user.is_superuser or user.is_staff or has_management_access(user) or user.groups.exists())


class Outcome:
    """What happened, for the view and the tests. The page shows the same thing for every outcome but "invalid"."""

    SENT, EXISTS, NOT_ELIGIBLE, LIMITED, INVALID = "sent", "exists", "not_eligible", "limited", "invalid"


@transaction.atomic
def register(email, password, language, *, ip, full_name=""):
    """Create the switched-off account and send the link. Returns (outcome, password errors)."""
    from .tasks import send_account_exists, send_verification

    email = (email or "").strip().lower()
    full_name = " ".join((full_name or "").split())[:NAME_MAX]
    try:
        validate_password(password, User(email=email, full_name=full_name))
    except Exception as exc:  # ValidationError: shown on the form, nothing is created
        return Outcome.INVALID, list(getattr(exc, "messages", [str(exc)]))
    if ratelimit.hit(f"signup:ip:{ip}", PER_IP) or ratelimit.hit(f"signup:email:{_hash(email)}", PER_EMAIL):
        return Outcome.LIMITED, []
    employee = _record(email)
    if _switched_off(employee):
        audit.record("auth.signup_refused", details={"reason": "switched_off", "email_hash": _hash(email)[:16]})
        return Outcome.NOT_ELIGIBLE, []
    user = (employee.user if employee else None) or User.objects.filter(email__iexact=email).first()
    if user is not None and (user.is_active or not _plain_employee(user)):
        # Someone already has this account (or it is the Administrator): they get an email telling them so, with the
        # way back in. The page says nothing different, so the address's owner learns it and nobody else does.
        send_account_exists.delay(user.pk)
        audit.record("auth.signup_existing", actor=user)
        return Outcome.EXISTS, []
    if user is None:
        user = User(email=email)
    # Whatever arrives with the request, a registered account is an ordinary employee account.
    user.is_staff = user.is_superuser = False
    user.full_name = full_name or (employee.full_name if employee else "")
    user.preferred_language = language if language in User.Language.values else (employee.preferred_language if employee else "ar")
    user.is_active = False
    user.set_password(password)
    user.save()
    user.groups.clear()
    user.user_permissions.clear()
    if employee is not None and employee.user_id != user.pk:
        employee.user = user
        employee.save(update_fields=["user", "updated_at"])
    audit.record("auth.signup", actor=user, target=employee)
    send_verification.delay(user.pk)
    return Outcome.SENT, []


def issue(user):
    """A new link for this user (the older ones stop working). Returns the token, which is never stored."""
    token = secrets.token_urlsafe(32)
    now = timezone.now()
    EmailVerification.objects.filter(user=user, used_at=None, revoked_at=None).update(revoked_at=now)
    EmailVerification.objects.create(user=user, token_hash=_hash(token), expires_at=now + TOKEN_TTL)
    return token


def resend(email, *, ip):
    """Another link, with the same limits as signing up. Says nothing about whether the address exists."""
    from .tasks import send_verification

    email = (email or "").strip().lower()
    if ratelimit.remaining_cooldown(f"signup:resend:{_hash(email)}", RESEND_COOLDOWN):
        return Outcome.LIMITED
    if ratelimit.hit(f"signup:ip:{ip}", PER_IP) or ratelimit.hit(f"signup:email:{_hash(email)}", PER_EMAIL):
        return Outcome.LIMITED
    user = User.objects.filter(email__iexact=email, is_active=False).first()
    if user is None or not _plain_employee(user) or _switched_off(_record(email)):
        return Outcome.NOT_ELIGIBLE
    send_verification.delay(user.pk, True)
    audit.record("auth.verification_resent", actor=user)
    return Outcome.SENT


def check(token):
    """Whether a link would work now (for the page shown when it is opened). Changes nothing."""
    found = EmailVerification.objects.filter(token_hash=_hash(token or "")).first()
    if found is None:
        return "unknown"
    if found.used_at:
        return "used"
    if found.revoked_at:
        return "replaced"
    if found.expires_at <= timezone.now():
        return "expired"
    return "valid"


@transaction.atomic
def confirm(token, *, ip):
    """Switch the account on as an ordinary employee. Returns (user or None, state)."""
    from apps.people.models import Employee

    if ratelimit.blocked(f"signup:confirm:{ip}", CONFIRM_FAILURES):
        return None, "limited"
    found = EmailVerification.objects.select_for_update().select_related("user").filter(token_hash=_hash(token or "")).first()
    state = "valid" if found and not found.used_at and not found.revoked_at and found.expires_at > timezone.now() else None
    if state is None:
        ratelimit.hit(f"signup:confirm:{ip}", CONFIRM_FAILURES)
        state = check(token)
        audit.record("auth.verification_failed", details={"state": state}, actor=found.user if found else None)
        return None, state
    now = timezone.now()
    found.used_at = now
    found.save(update_fields=["used_at"])
    EmailVerification.objects.filter(user=found.user, used_at=None).exclude(pk=found.pk).update(revoked_at=now)
    user = found.user
    employee = getattr(user, "employee", None) or Employee.objects.filter(email__iexact=user.email).first()
    if employee is not None and employee.source == Employee.Source.SELF:
        # A participant of the earlier awareness experience who has now proved the address: an Academy employee from here on.
        employee.source = Employee.Source.ACADEMY
    if not _plain_employee(user) or _switched_off(employee):
        audit.record("auth.verification_failed", details={"state": "not_eligible"}, actor=user)
        return None, "unknown"
    user.is_active = True
    user.save(update_fields=["is_active"])
    if employee is None:
        employee = Employee.objects.create(
            full_name=user.full_name or user.email.split("@")[0], email=user.email, preferred_language=user.preferred_language,
            source=Employee.Source.ACADEMY, account_status=Employee.AccountStatus.ACTIVE, email_verified_at=now, user=user)
    else:
        employee.user = user
        employee.account_status = Employee.AccountStatus.ACTIVE
        employee.email_verified_at = now
        employee.save(update_fields=["user", "source", "account_status", "email_verified_at", "updated_at"])
    audit.record("auth.verified", actor=user, target=employee)
    return user, "valid"
