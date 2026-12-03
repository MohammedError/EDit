"""Passwordless sign-in for employees by single-use email link (see ADR 0002)."""

import hashlib
import secrets
from datetime import timedelta

from django.conf import settings
from django.core.cache import cache
from django.db import transaction
from django.template.loader import render_to_string
from django.urls import reverse
from django.utils import timezone, translation

from .models import LoginToken, User
from .roles import has_management_access

TOKEN_TTL = timedelta(minutes=15)
PER_EMAIL_LIMIT = (3, 15 * 60)  # 3 links per 15 minutes per address
PER_IP_LIMIT = (20, 60 * 60)  # 20 requests per hour per IP


def _hash(token):
    return hashlib.sha256(token.encode()).hexdigest()


def _rate_limited(key, limit):
    count, window = limit
    added = cache.add(key, 1, window)
    if added:
        return False
    try:
        current = cache.incr(key)
    except ValueError:
        cache.set(key, 1, window)
        return False
    return current > count


def eligible_employee(email):
    from apps.people.models import Employee

    employee = Employee.objects.filter(email__iexact=(email or "").strip()).select_related("user").first()
    if employee is None or not employee.can_receive_email:
        return None
    if employee.account_status == Employee.AccountStatus.DISABLED:
        return None
    if employee.user is not None and (not employee.user.is_active or has_management_access(employee.user)):
        return None  # management accounts must use a password
    return employee


@transaction.atomic
def ensure_user(employee):
    from apps.people.models import Employee

    user = employee.user
    if user is None:
        user = User.objects.filter(email__iexact=employee.email).first()
        if user is None:
            user = User(email=employee.email)
            user.set_unusable_password()
        elif has_management_access(user) or not user.is_active:
            return None  # never attach an existing management/disabled account to email sign-in
    user.full_name = employee.full_name
    user.preferred_language = employee.preferred_language
    user.save()
    if employee.user_id != user.pk:
        employee.user = user
    if employee.account_status in (Employee.AccountStatus.NOT_INVITED, Employee.AccountStatus.INVITED):
        employee.account_status = Employee.AccountStatus.ACTIVE
    employee.save(update_fields=["user", "account_status", "updated_at"])
    return user


def request_link(email, *, ip, next_url=""):
    """Always behaves the same for unknown addresses. Returns True when a link was actually sent (for tests/logs)."""
    email = (email or "").strip().lower()
    if _rate_limited(f"magic:ip:{ip}", PER_IP_LIMIT) or _rate_limited(f"magic:email:{_hash(email)}", PER_EMAIL_LIMIT):
        return False
    employee = eligible_employee(email)
    if employee is None:
        return False
    user = ensure_user(employee)
    if user is None:
        return False
    token = secrets.token_urlsafe(32)
    LoginToken.objects.create(
        user=user, token_hash=_hash(token), expires_at=timezone.now() + TOKEN_TTL, next_url=next_url[:300]
    )
    send_link_email(user, token)
    return True


def send_link_email(user, token):
    from apps.campaigns import email_service
    from apps.campaigns.rendering import RenderedEmail

    url = settings.SITE_URL + reverse("magic_link", args=[token])
    language = user.preferred_language
    with translation.override(language):
        context = {
            "lang": language,
            "dir": "rtl" if language == "ar" else "ltr",
            "align": "right" if language == "ar" else "left",
            "name": user.get_short_name(),
            "url": url,
            "minutes": int(TOKEN_TTL.total_seconds() // 60),
            "company_name": settings.COMPANY_NAME,
        }
        subject = translation.gettext("Your sign-in link for EVE'S ARTS Academy")
        html = render_to_string("emails/sign_in.html", {**context, "subject": subject})
        text = render_to_string("emails/sign_in.txt", context)
    email, message_id = email_service.build_message(RenderedEmail(subject, text, html, language), user.email)
    return email_service.send(email, message_id)


@transaction.atomic
def consume(token):
    """Return the user for a valid, unused, unexpired token and mark it used; otherwise None."""
    record = (
        LoginToken.objects.select_for_update().select_related("user").filter(token_hash=_hash(token or "")).first()
    )
    if record is None or record.used_at is not None or record.expires_at < timezone.now():
        return None, ""
    user = record.user
    if not user.is_active or has_management_access(user):
        return None, ""
    employee = getattr(user, "employee", None)
    if employee is None or not eligible_employee(employee.email):
        return None, ""
    record.used_at = timezone.now()
    record.save(update_fields=["used_at"])
    # Any other outstanding links for this user are invalidated.
    LoginToken.objects.filter(user=user, used_at__isnull=True).exclude(pk=record.pk).update(used_at=timezone.now())
    return user, record.next_url


def token_is_valid(token):
    return LoginToken.objects.filter(
        token_hash=_hash(token or ""), used_at__isnull=True, expires_at__gte=timezone.now()
    ).exists()
