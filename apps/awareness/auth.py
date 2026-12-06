"""Email-code sign-in and bearer sessions for the employee journey.

Guarantees
- No account enumeration: requesting a code, and every failed verification, looks the same whether or not the
  address is on the roster. Attempt counters and cooldowns are keyed on a hash of the *typed* address, so they
  behave identically for unknown addresses.
- Codes are 6 digits, valid 5 minutes, single use, at most 5 wrong tries. Each new request invalidates the
  previous code. The code is derived from a random nonce with a keyed HMAC and never stored or logged.
- Session tokens are random (256 bits), sent as `Authorization: Bearer`, stored only as SHA-256, and expire after
  2 hours. They are never placed in URLs, cookies or logs.
"""

import hashlib
import secrets
from dataclasses import dataclass
from datetime import timedelta

from django.conf import settings
from django.core.cache import cache
from django.db import transaction
from django.utils import timezone
from django.utils.crypto import constant_time_compare, salted_hmac

from apps.core import audit, ratelimit

from . import services
from .models import EmailCode, ParticipantSession

CODE_TTL = timedelta(minutes=5)
CODE_DIGITS = 6
MAX_FAILED = 5
RESEND_COOLDOWN = 60  # seconds
SESSION_TTL = timedelta(hours=2)

REQUEST_PER_EMAIL = ratelimit.Limit(5, 3600)


def request_per_ip():
    # Read on each call so the ceiling can be tuned per deployment (settings.AWARENESS_CODE_REQUESTS_PER_IP_HOUR).
    return ratelimit.Limit(settings.AWARENESS_CODE_REQUESTS_PER_IP_HOUR, 3600)


def verify_per_ip():
    return ratelimit.Limit(settings.AWARENESS_CODE_CHECKS_PER_IP_10MIN, 600)


def derive_code(nonce):
    value = salted_hmac("apps.awareness.email-code", nonce, algorithm="sha256").hexdigest()
    return f"{int(value, 16) % 10**CODE_DIGITS:0{CODE_DIGITS}d}"


def _email_key(email):
    return ratelimit.digest(email, "awareness-email")


def _fails_key(email):
    return f"awareness:fails:{_email_key(email)}"


def eligible_employee(email):
    """The roster employee who may sign in with this address, or None (inactive, undeliverable or disabled)."""
    from apps.people.models import Employee

    employee = Employee.objects.filter(email__iexact=email).first()
    if employee is None or not employee.can_receive_email:
        return None
    if employee.account_status == Employee.AccountStatus.DISABLED:
        return None
    return employee


@dataclass
class RequestResult:
    accepted: bool
    retry_after: int = 0
    code: EmailCode | None = None  # set only when a code was really issued (never exposed by the API)


def request_code(*, email, name, language, request=None):
    ip = audit.client_ip(request) or "unknown"
    retry = ratelimit.hit(f"awareness:req:ip:{ip}", request_per_ip())
    if retry:
        return RequestResult(False, retry)
    key = _email_key(email)
    retry = ratelimit.remaining_cooldown(f"awareness:cooldown:{key}", RESEND_COOLDOWN)
    if retry:
        return RequestResult(False, retry)
    retry = ratelimit.hit(f"awareness:req:email:{key}", REQUEST_PER_EMAIL)
    if retry:
        return RequestResult(False, retry)
    ratelimit.clear(_fails_key(email))  # a new code starts a fresh set of tries

    employee = eligible_employee(email)
    if employee is None:
        return RequestResult(True)
    now = timezone.now()
    with transaction.atomic():
        EmailCode.objects.filter(employee=employee, consumed_at__isnull=True, invalidated_at__isnull=True).update(
            invalidated_at=now
        )
        code = EmailCode.objects.create(
            employee=employee, nonce=secrets.token_hex(16), requested_name=name, requested_language=language,
            expires_at=now + CODE_TTL,
        )
    audit.record("awareness.code_requested", request=request, target=employee, details={"code_id": code.pk})
    return RequestResult(True, code=code)


@dataclass
class VerifyResult:
    ok: bool
    error: str = ""
    attempts_left: int = 0
    retry_after: int = 0
    token: str = ""
    session: ParticipantSession | None = None


def _failed(email, code_record):
    if code_record is not None:
        code_record.failed_attempts += 1
        fields = ["failed_attempts"]
        if code_record.failed_attempts >= MAX_FAILED:
            code_record.invalidated_at = timezone.now()
            fields.append("invalidated_at")
        code_record.save(update_fields=fields)
    key = _fails_key(email)
    blocked = ratelimit.hit(key, ratelimit.Limit(MAX_FAILED, int(CODE_TTL.total_seconds()) * 2))
    left = max(0, MAX_FAILED - int(cache.get(key) or 1))
    if blocked or left == 0:
        return VerifyResult(False, "too_many_attempts", 0)
    return VerifyResult(False, "invalid_code", left)


def verify_code(*, email, code, request=None):
    ip = audit.client_ip(request) or "unknown"
    retry = ratelimit.hit(f"awareness:verify:ip:{ip}", verify_per_ip())
    if retry:
        return VerifyResult(False, "rate_limited", retry_after=retry)
    if int(cache.get(_fails_key(email)) or 0) >= MAX_FAILED:
        return VerifyResult(False, "too_many_attempts", 0)
    code = "".join(ch for ch in str(code or "") if ch.isdigit())

    employee = eligible_employee(email)
    with transaction.atomic():
        record = None
        if employee is not None:
            record = (
                EmailCode.objects.select_for_update()
                .filter(employee=employee, consumed_at__isnull=True, invalidated_at__isnull=True)
                .order_by("-created_at")
                .first()
            )
        valid = (
            record is not None
            and len(code) == CODE_DIGITS
            and record.expires_at > timezone.now()
            and record.failed_attempts < MAX_FAILED
            and constant_time_compare(derive_code(record.nonce), code)
        )
        if not valid:
            result = _failed(email, record)
            if employee is not None:
                audit.record("awareness.code_failed", request=request, target=employee,
                             details={"attempts_left": result.attempts_left})
            return result
        now = timezone.now()
        record.consumed_at = now
        record.save(update_fields=["consumed_at"])
        participation = services.start_or_resume(
            employee, name=record.requested_name, language=record.requested_language, verified_at=now
        )
        token, session = create_session(participation)
    ratelimit.clear(_fails_key(email))
    audit.record("awareness.verified", request=request, target=employee, details={"participation": participation.pk})
    return VerifyResult(True, token=token, session=session)


def _token_hash(token):
    return hashlib.sha256(token.encode()).hexdigest()


def create_session(participation):
    token = secrets.token_urlsafe(32)
    session = ParticipantSession.objects.create(
        participation=participation, token_hash=_token_hash(token), expires_at=timezone.now() + SESSION_TTL
    )
    return token, session


def authenticate(request):
    """The live session for this request's bearer token, or None."""
    header = request.META.get("HTTP_AUTHORIZATION", "")
    if not header.startswith("Bearer "):
        return None
    token = header[7:].strip()
    if not 20 <= len(token) <= 128:
        return None
    now = timezone.now()
    session = (
        ParticipantSession.objects.select_related("participation__employee", "participation__experience")
        .filter(token_hash=_token_hash(token), revoked_at__isnull=True, expires_at__gt=now)
        .first()
    )
    if session is None:
        return None
    employee = session.participation.employee
    if eligible_employee(employee.email) is None:
        return None  # disabled, left the company or undeliverable since the session started
    if session.last_used_at is None or now - session.last_used_at > timedelta(minutes=1):
        ParticipantSession.objects.filter(pk=session.pk).update(last_used_at=now)
    return session


def revoke(session):
    ParticipantSession.objects.filter(pk=session.pk, revoked_at__isnull=True).update(revoked_at=timezone.now())
