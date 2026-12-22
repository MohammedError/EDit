"""Campaign lifecycle and the idempotent per-message delivery routine."""

import secrets
from datetime import datetime, time, timedelta

from django.conf import settings
from django.contrib.auth.hashers import check_password, make_password
from django.db import transaction
from django.db.models import Q
from django.utils import timezone
from django.utils.html import escape, linebreaks

from apps.core import audit

from . import email_service
from .audience import eligible_employees
from .models import Campaign, Message, ProviderVerification
from .rendering import render_campaign_email

STALE_CLAIM = timedelta(minutes=15)
STALE_QUEUE = timedelta(minutes=15)
EARLY_SLACK = timedelta(seconds=30)


class CampaignError(Exception):
    def __init__(self, code):
        super().__init__(code)
        self.code = code


# ---- Launch ----------------------------------------------------------------------------------


def launch(campaign, user, *, confirmed_count, scheduled_at=None, request=None):
    """Explicitly confirmed launch. `confirmed_count` must equal the live eligible count."""
    with transaction.atomic():
        campaign = Campaign.objects.select_for_update().get(pk=campaign.pk)
        if campaign.status != Campaign.Status.DRAFT:
            raise CampaignError("not_draft")
        if not email_service.sending_allowed():
            raise CampaignError("provider_not_verified")
        eligible = eligible_employees(campaign).count()
        if eligible == 0:
            raise CampaignError("no_recipients")
        if confirmed_count != eligible:
            raise CampaignError("count_mismatch")
        campaign.launched_by = user
        campaign.launched_at = timezone.now()
        if scheduled_at and scheduled_at > timezone.now():
            campaign.status = Campaign.Status.SCHEDULED
            campaign.scheduled_at = scheduled_at
            campaign.save()
            audit.record(
                "campaign.schedule", request=request, actor=user, target=campaign,
                details={"recipients": eligible, "scheduled_at": scheduled_at.isoformat()},
            )
            return campaign
        campaign.save()
        audit.record("campaign.launch", request=request, actor=user, target=campaign, details={"recipients": eligible})
        start(campaign)
    return campaign


def start(campaign):
    """Create one Message per eligible recipient (idempotent) and enqueue them after commit."""
    campaign.status = Campaign.Status.SENDING
    campaign.test_mode = settings.EMAIL_TEST_MODE
    campaign.started_at = campaign.started_at or timezone.now()
    campaign.finished_at = None
    campaign.save(update_fields=["status", "test_mode", "started_at", "finished_at", "updated_at"])
    Message.objects.bulk_create(
        [
            Message(campaign=campaign, employee=e, recipient_email=e.email, language=e.preferred_language)
            for e in eligible_employees(campaign).only("pk", "email", "preferred_language")
        ],
        ignore_conflicts=True,
        batch_size=1000,
    )
    transaction.on_commit(lambda: enqueue_pending(campaign.pk))


def enqueue_pending(campaign_id):
    from .tasks import send_message

    ids = list(Message.objects.filter(campaign_id=campaign_id, status=Message.Status.PENDING).values_list("pk", flat=True))
    now = timezone.now()
    Message.objects.filter(pk__in=ids, status=Message.Status.PENDING).update(
        status=Message.Status.QUEUED, queued_at=now, next_attempt_at=now
    )
    for pk in ids:
        send_message.delay(pk)
    finalize_if_done(campaign_id)


def cancel_schedule(campaign, user, request=None):
    updated = Campaign.objects.filter(pk=campaign.pk, status=Campaign.Status.SCHEDULED).update(
        status=Campaign.Status.DRAFT, scheduled_at=None, launched_at=None, launched_by=None
    )
    if updated:
        audit.record("campaign.unschedule", request=request, actor=user, target=campaign)
    return bool(updated)


def dispatch_due():
    """Start scheduled campaigns whose time has come; recover stuck messages. Run every minute."""
    now = timezone.now()
    for campaign_id in Campaign.objects.filter(status=Campaign.Status.SCHEDULED, scheduled_at__lte=now).values_list("pk", flat=True):
        with transaction.atomic():
            campaign = Campaign.objects.select_for_update().get(pk=campaign_id)
            if campaign.status != Campaign.Status.SCHEDULED:
                continue
            if not email_service.sending_allowed():
                audit.record("campaign.dispatch_blocked", target=campaign, details={"reason": "provider_not_verified"})
                continue
            audit.record("campaign.dispatch", target=campaign)
            start(campaign)
    recover_stuck(now)


def recover_stuck(now=None):
    from .tasks import send_message

    now = now or timezone.now()
    # Claimed but never finished: the outcome is unknown, so we must NOT resend automatically.
    stuck = Message.objects.filter(status=Message.Status.QUEUED, claimed_at__lt=now - STALE_CLAIM)
    for msg in stuck:
        _fail(msg, "outcome_unknown", "Worker stopped during sending; the provider may or may not have accepted it. Review before retrying.")
    # Queued but never picked up (broker outage), or held until a later time (back-off, daily limit) that has
    # passed: safe to enqueue again. Bumping next_attempt_at stops this from re-enqueuing it every minute.
    overdue = now - STALE_QUEUE
    lost = Message.objects.filter(status=Message.Status.QUEUED, claimed_at__isnull=True).filter(
        Q(next_attempt_at__lt=overdue) | Q(next_attempt_at__isnull=True, queued_at__lt=overdue)
    )
    ids = list(lost.values_list("pk", flat=True))
    Message.objects.filter(pk__in=ids).update(next_attempt_at=now)
    for pk in ids:
        send_message.delay(pk)


def _local_midnight(now, days=0):
    day = timezone.localdate(now) + timedelta(days=days)
    return timezone.make_aware(datetime.combine(day, time.min))


def daily_limit_reached(now=None):
    """True when EMAIL_DAILY_LIMIT (0 = unlimited) messages were already sent today (server time zone)."""
    limit = settings.EMAIL_DAILY_LIMIT
    if not limit:
        return False
    now = now or timezone.now()
    sent_today = Message.objects.filter(sent_at__gte=_local_midnight(now)).count()
    return sent_today >= limit


# ---- Delivery ----------------------------------------------------------------------------------


def deliver(message_id):
    """Send one message at most once. Returns None when finished, or a retry delay in seconds."""
    with transaction.atomic():
        # Lock only the message row: PostgreSQL refuses FOR UPDATE on the nullable side of an outer join
        # (Message.employee is nullable), and SQLite ignores FOR UPDATE, so only PostgreSQL shows the error.
        msg = (
            Message.objects.select_for_update(of=("self",))
            .select_related("campaign", "employee")
            .filter(pk=message_id)
            .first()
        )
        if msg is None or msg.status != Message.Status.QUEUED:
            return None  # already handled (sent/failed/etc.)
        if msg.claimed_at is not None:
            # Another worker holds it, or a previous attempt crashed mid-send; recover_stuck decides later.
            return None
        now = timezone.now()
        if msg.next_attempt_at and msg.next_attempt_at > now + EARLY_SLACK:
            # A duplicate task arrived before the back-off / hold ended. The scheduled run (or recover_stuck)
            # handles it, so drop this one instead of sending early or starting a second retry chain.
            return None
        employee = msg.employee
        if employee is None or not employee.can_receive_email or employee.email != msg.recipient_email:
            _fail(msg, "recipient_ineligible", "Recipient was deactivated, suppressed or changed email after queueing.")
            return None
        if daily_limit_reached(now):
            # Hold until tomorrow without using an attempt. recover_stuck re-enqueues it after midnight.
            msg.next_attempt_at = _local_midnight(now, days=1)
            msg.error_code, msg.last_error = "daily_limit", "Daily sending limit reached; will send tomorrow."
            msg.save(update_fields=["next_attempt_at", "error_code", "last_error", "updated_at"])
            return None
        msg.claimed_at = now
        msg.attempts += 1
        msg.save(update_fields=["claimed_at", "attempts", "updated_at"])

    rendered = render_campaign_email(msg.campaign, first_name=employee.first_name, language=msg.language)
    email, message_id_header = email_service.build_message(
        rendered, msg.recipient_email, headers={"X-Academy-Campaign": str(msg.campaign_id)}
    )
    result = email_service.send(email, message_id_header)

    with transaction.atomic():
        msg = Message.objects.select_for_update().get(pk=message_id)
        if result.ok:
            msg.status = Message.Status.SENT
            msg.sent_at = timezone.now()
            msg.provider_message_id = result.provider_message_id
            msg.error_code = msg.last_error = ""
            msg.save()
            retry_in = None
        elif result.temporary and msg.attempts < settings.EMAIL_MAX_ATTEMPTS:
            msg.claimed_at = None  # release: nothing was accepted by the provider
            msg.error_code, msg.last_error = result.error_code, result.error
            retry_in = min(60 * 2 ** (msg.attempts - 1), 3600)
            msg.next_attempt_at = timezone.now() + timedelta(seconds=retry_in)
            msg.save(update_fields=["claimed_at", "error_code", "last_error", "next_attempt_at", "updated_at"])
        else:
            _fail(msg, result.error_code, result.error)
            if result.error_code == "recipient_refused" and not result.temporary and msg.employee_id:
                from apps.people.models import Employee

                Employee.objects.filter(pk=msg.employee_id).update(
                    email_status=Employee.EmailStatus.REJECTED, email_status_reason=result.error[:255]
                )
            retry_in = None
    if retry_in is None:
        finalize_if_done(msg.campaign_id)
    return retry_in


def _fail(msg, code, error):
    msg.status = Message.Status.FAILED
    msg.failed_at = timezone.now()
    msg.error_code = code[:40]
    msg.last_error = error
    msg.save()


def finalize_if_done(campaign_id):
    open_states = [Message.Status.PENDING, Message.Status.QUEUED]
    if not Message.objects.filter(campaign_id=campaign_id, status__in=open_states).exists():
        Campaign.objects.filter(pk=campaign_id, status=Campaign.Status.SENDING).update(
            status=Campaign.Status.COMPLETED, finished_at=timezone.now()
        )


def retry_failed(campaign, user, *, include_unknown=False, request=None):
    """Re-queue failed messages after an administrator reviewed them. Bounced messages are never retried."""
    with transaction.atomic():
        qs = Message.objects.select_for_update().filter(campaign=campaign, status=Message.Status.FAILED)
        qs = qs.exclude(error_code="recipient_ineligible")
        if not include_unknown:
            qs = qs.exclude(error_code="outcome_unknown")
        ids = [m.pk for m in qs if m.employee and m.employee.can_receive_email]
        Message.objects.filter(pk__in=ids).update(
            status=Message.Status.PENDING, claimed_at=None, failed_at=None, attempts=0
        )
        if ids:
            Campaign.objects.filter(pk=campaign.pk).update(status=Campaign.Status.SENDING, finished_at=None)
            audit.record(
                "campaign.retry", request=request, actor=user, target=campaign,
                details={"messages": len(ids), "include_unknown": include_unknown},
            )
            transaction.on_commit(lambda: enqueue_pending(campaign.pk))
    return len(ids)


# ---- Test email & provider verification -------------------------------------------------------


def send_test(campaign, user, *, language, request=None):
    rendered = render_campaign_email(campaign, first_name=user.get_short_name(), language=language)
    rendered.subject = f"TEST {rendered.subject}"
    email, message_id = email_service.build_message(rendered, user.email)
    result = email_service.send(email, message_id)
    audit.record(
        "campaign.test_email", request=request, actor=user, target=campaign,
        details={"language": language, "ok": result.ok, "error": result.error_code, "test_mode": settings.EMAIL_TEST_MODE},
    )
    return result


def start_provider_verification(user, request=None):
    if settings.EMAIL_TEST_MODE:
        raise CampaignError("test_mode_on")
    code = f"{secrets.randbelow(10**6):06d}"
    from django.utils import translation

    from .rendering import RenderedEmail

    with translation.override(user.preferred_language):
        from django.utils.translation import gettext as _

        subject = _("EVES ARTS Academy: email provider verification code")
        text = _("Your verification code is: %(code)s\n\nEnter it on the email provider page to enable real sending.") % {"code": code}
    rendered = RenderedEmail(subject=subject, text=text, html=linebreaks(escape(text)), language=user.preferred_language)
    email, message_id = email_service.build_message(rendered, user.email)
    result = email_service.send(email, message_id, requested=True)  # to the signed in operator's own address only
    if result.ok:
        ProviderVerification.objects.create(
            fingerprint=email_service.provider_fingerprint(), sent_to=user.email,
            code_hash=make_password(code), created_by=user,
        )
    audit.record("email_provider.verification_sent", request=request, actor=user, details={"ok": result.ok, "error": result.error_code})
    return result


def confirm_provider_verification(user, code, request=None):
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

