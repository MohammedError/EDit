"""Anyone creates their own Academy account with an address they own, and proves it is theirs.

Who may sign up: anyone, with any personal or work address. There is no roster check and no company domain. The account
is created switched off and becomes an ordinary employee account the moment the address is confirmed: no administrator
approval, no management role, ever. Exactly one Administrator exists and nobody can register as one or become one here.

Someone the company already added to its list who registers with that same address is joined to their record. Someone
the company switched off stays switched off.

The page says the same thing for every address, so nobody can learn from it whether an address already has an account.

The confirmation code (apps/accounts/codes.py), sent by email and typed on the page shown after signing up:
- 6 random digits; only an HMAC of it is stored, the code itself exists only in the email;
- valid for 30 minutes and once; the three newest codes stay good together (emails can arrive late or out of order);
- 5 wrong tries in all cancel them; wrong tries are also counted per network address and stopped after 20 in 10 minutes;
- at most one new code a minute per address (a second press of the button sends nothing), 5 an hour per address and
  20 an hour per network address;
- every step is in the audit log, never the code or the password.

Email never carries a link: the mail provider routes every link through its click tracker, which failed on
24 December 2026. The Administrator can still hand someone a confirmation link directly (accounts admin action): it
goes straight to the Academy, never through email. Opening that link changes nothing; confirming it (a POST) does.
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
    # The same form sent twice (a double tap) sends one code: on 24 December 2026 two codes went out a second apart.
    if not ratelimit.remaining_cooldown(f"signup:resend:{_hash(email)}", RESEND_COOLDOWN):
        send_verification.delay(user.pk)
    return Outcome.SENT, []


def _pending(user):
    return EmailVerification.objects.filter(user=user, purpose=EmailVerification.Purpose.VERIFY, used_at=None,
                                            revoked_at=None)


def issue(user):
    """A confirmation link the Administrator hands over directly (never emailed). Older codes and links stop working.
    Returns the token, which is never stored."""
    token = secrets.token_urlsafe(32)
    now = timezone.now()
    _pending(user).update(revoked_at=now)
    EmailVerification.objects.create(user=user, token_hash=_hash(token), expires_at=now + TOKEN_TTL)
    return token


def _live_codes(user, now):
    return _pending(user).exclude(code_hash="").filter(expires_at__gt=now)


def issue_code(user):
    """A new code for the confirmation email; the two newest earlier codes stay good. Returns the code, never stored."""
    from . import codes

    code, salt, now = codes.new(), codes.salt(), timezone.now()
    with transaction.atomic():
        codes.make_room(_live_codes(user, now), now)
        EmailVerification.objects.create(user=user, token_hash=salt, code_hash=codes.digest(salt, code), expires_at=now + TOKEN_TTL)
    return code


def resend(email, *, ip):
    """Another code, with the same limits as signing up. Says nothing about whether the address exists."""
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


def _link(token):
    """A confirmation link's row: links only (a code's row is never found by a token)."""
    return EmailVerification.objects.filter(token_hash=_hash(token or ""), code_hash="", purpose=EmailVerification.Purpose.VERIFY)


def check(token):
    """Whether a link would work now (for the page shown when it is opened). Changes nothing."""
    found = _link(token).first()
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
    """A link handed over by the Administrator switches the account on. Returns (user or None, state)."""
    if ratelimit.blocked(f"signup:confirm:{ip}", CONFIRM_FAILURES):
        return None, "limited"
    found = _link(token).select_for_update().select_related("user").first()
    state = "valid" if found and not found.used_at and not found.revoked_at and found.expires_at > timezone.now() else None
    if state is None:
        ratelimit.hit(f"signup:confirm:{ip}", CONFIRM_FAILURES)
        state = check(token)
        audit.record("auth.verification_failed", details={"state": state}, actor=found.user if found else None)
        return None, state
    return _activate(found)


@transaction.atomic
def confirm_code(email, code, *, ip):
    """The code from the email switches the account on. Returns (user or None, state): "valid", "wrong" or "limited".
    A wrong address, a wrong code, an old or used code all read "wrong", so the page reveals nothing about the address."""
    from . import codes

    if ratelimit.blocked(f"signup:confirm:{ip}", CONFIRM_FAILURES):
        return None, "limited"
    now = timezone.now()
    email = (email or "").strip().lower()
    user = User.objects.filter(email__iexact=email, is_active=False).first() if email else None
    found, rows = codes.find(_live_codes(user, now).select_related("user"), code) if user else (None, [])
    if found is None:
        ratelimit.hit(f"signup:confirm:{ip}", CONFIRM_FAILURES)
        if rows:
            codes.count_wrong(rows, now)
        audit.record("auth.verification_failed", details={"state": "wrong_code"}, actor=user)
        return None, "wrong"
    user, state = _activate(found)
    return (user, state) if user is not None else (None, "wrong")


def awaiting(email, password):
    """Whether these are the right address and password of an account still waiting for its code. The sign in page then
    leads to the code instead of saying the details are wrong. Only the account's owner knows the password."""
    email = (email or "").strip().lower()
    user = User.objects.filter(email__iexact=email, is_active=False).first() if email else None
    return bool(user and _plain_employee(user) and user.has_usable_password() and user.check_password(password or "")
                and EmailVerification.objects.filter(user=user, purpose=EmailVerification.Purpose.VERIFY).exists()
                and not _switched_off(_record(email)))


def _activate(found):
    """Use this proof and switch its account on as an ordinary employee. The caller holds the row locked."""
    from apps.people.models import Employee

    now = timezone.now()
    found.used_at = now
    found.save(update_fields=["used_at"])
    EmailVerification.objects.filter(user=found.user, purpose=EmailVerification.Purpose.VERIFY, used_at=None,
                                     revoked_at=None).exclude(pk=found.pk).update(revoked_at=now)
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
