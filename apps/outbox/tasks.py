"""The outbox worker: claims a queued row, renders it, hands it to the mail server and records exactly what happened.

Only the row id travels through Redis. Status changes are conditional updates, so two workers can never send the
same row twice, and a crash between hand-over and bookkeeping is reported as `outcome_unknown` rather than resent.
"""

import logging
from datetime import timedelta

from celery import shared_task
from django.conf import settings
from django.db.models import F, Q
from django.utils import timezone

from . import render
from .models import OutboundEmail

logger = logging.getLogger(__name__)
S = OutboundEmail.Status
STALE_AFTER = timedelta(minutes=15)


def backoff_seconds(attempts):
    return min(30 * 2 ** max(attempts - 1, 0), 3600)  # 30s, 1m, 2m, 4m ... capped at 1h


def _settle_broadcast(email):
    if email.kind == OutboundEmail.Kind.BROADCAST and not email.options.get("test"):
        from apps.mailings import broadcasts
        from apps.mailings.models import Broadcast

        found = Broadcast.objects.filter(pk=email.options.get("broadcast")).first()
        if found:
            broadcasts.settle(found)


def _finish(email, status, error="", detail="", **fields):
    now = timezone.now()
    values = {"status": status, "last_error": error[:40], "last_error_detail": detail[:300], "updated_at": now,
              **fields}
    if status in OutboundEmail.FINAL:
        values["finished_at"] = now
    OutboundEmail.objects.filter(pk=email.pk).update(**values)
    if status in (S.FAILED, S.BLOCKED):
        # Class of failure only: never the address, the code or the message.
        logger.warning("outbound email %s (%s) %s: %s", email.pk, email.kind, status, error)
    if status in OutboundEmail.FINAL:
        _settle_broadcast(email)
    return status


def _side_effects(email, now):
    from apps.awareness.models import AwarenessCertificate, EmailCode

    if email.code_id:
        EmailCode.objects.filter(pk=email.code_id).update(sent_at=now, send_error="")
    if email.certificate_id and email.kind in (OutboundEmail.Kind.CERTIFICATE,
                                               OutboundEmail.Kind.CERTIFICATE_REISSUED):
        AwarenessCertificate.objects.filter(pk=email.certificate_id, emailed_at__isnull=True).update(emailed_at=now)


def _record_code_error(email, error):
    from apps.awareness.models import EmailCode

    if email.code_id:
        EmailCode.objects.filter(pk=email.code_id).update(send_error=error[:40])


def daily_cap_reached():
    """The everyday ceiling for course messages. Broadcasts have their own share (see _broadcast_hold)."""
    since = timezone.now() - timedelta(days=1)
    used = OutboundEmail.objects.filter(accepted_at__gte=since).exclude(kind=OutboundEmail.Kind.BROADCAST).count()
    return used >= settings.OUTBOX_DAILY_LIMIT


def _broadcast_hold(email):
    """Seconds to wait before this broadcast email may go, or 0. Paused broadcasts wait for the Administrator (None)."""
    from apps.mailings.models import Broadcast

    if email.options.get("test"):
        return 0
    broadcast = Broadcast.objects.filter(pk=email.options.get("broadcast")).first()
    if broadcast is None or broadcast.status == Broadcast.Status.CANCELLED:
        return -1
    if broadcast.paused_at:
        return None
    since = timezone.now() - timedelta(days=1)
    accepted = OutboundEmail.objects.filter(kind=OutboundEmail.Kind.BROADCAST, accepted_at__gte=since).exclude(options__has_key="test")
    if accepted.count() < settings.BROADCAST_DAILY_LIMIT:
        return 0
    oldest = accepted.order_by("accepted_at").values_list("accepted_at", flat=True).first()
    return max(600, int((oldest + timedelta(days=1) - timezone.now()).total_seconds()) + 60)


def deliver_now(email_id):
    """Process one row. Returns the resulting status (or "skipped" if another worker owns it)."""
    from apps.campaigns import email_service

    now = timezone.now()
    claimed = OutboundEmail.objects.filter(pk=email_id, status=S.QUEUED).update(
        status=S.SENDING, claimed_at=now, attempts=F("attempts") + 1, updated_at=now)
    if not claimed:
        return "skipped"
    email = (OutboundEmail.objects.select_related("person", "code", "certificate__participation")
             .get(pk=email_id))
    if email.kind == OutboundEmail.Kind.BROADCAST:
        wait = _broadcast_hold(email)
        if wait == -1:
            return _finish(email, S.CANCELLED, "broadcast_cancelled")
        if wait is None or wait > 0:
            # Back in the queue without using an attempt: paused (the Administrator resumes it) or the daily share is used
            # up (it carries on by itself when the share frees up). Never sent twice: the row is the same.
            OutboundEmail.objects.filter(pk=email.pk, status=S.SENDING).update(
                status=S.QUEUED, attempts=F("attempts") - 1, last_error="paused" if wait is None else "quota", updated_at=timezone.now())
            if wait:
                deliver.apply_async((email.pk,), countdown=wait)
            return S.QUEUED

    if not email_service.sending_allowed():
        _record_code_error(email, "sending_disabled")
        return _finish(email, S.BLOCKED, "sending_disabled", "Test mode is off and no verified mail server is set up")
    # A test copy only ever goes to the signed in sender's own address (send_test, broadcasts.test): not a recipient list.
    if not email.options.get("test") and email_service.pilot_blocked(email.to_email):
        _record_code_error(email, "pilot_blocked")
        return _finish(email, S.BLOCKED, "pilot_blocked", "Recipient is outside EMAIL_PILOT_RECIPIENTS")
    if email.person_id and not email.person.can_receive_email:
        return _finish(email, S.BLOCKED, "suppressed", "Address is suppressed after a bounce or complaint")
    if email.kind != OutboundEmail.Kind.BROADCAST and daily_cap_reached():
        _record_code_error(email, "daily_cap")
        return _finish(email, S.BLOCKED, "daily_cap", f"OUTBOX_DAILY_LIMIT ({settings.OUTBOX_DAILY_LIMIT}) reached")

    try:
        message = render.build(email)
    except render.Cancel as exc:
        return _finish(email, S.CANCELLED, str(exc))

    msg, message_id = email_service.build_message(message.rendered, email.to_email, headers={
        "X-Pause-Ref": f"{email.kind}-{email.pk}",
    })
    if settings.EMAIL_REPLY_TO:
        msg.reply_to = [settings.EMAIL_REPLY_TO]
    for filename, content, mimetype in message.attachments:
        msg.attach(filename, content, mimetype)
    email_service.attach_inline(msg, message.inline)
    result = email_service.send(msg, message_id, requested=bool(email.options.get("test")))  # a test copy goes to its sender only
    done = timezone.now()
    if result.ok:
        OutboundEmail.objects.filter(pk=email.pk, status=S.SENDING).update(
            status=S.ACCEPTED, accepted_at=done, updated_at=done, message_id=message_id[:255],
            # SMTP servers return no id of their own (Postal answers a bare "250 OK"); an API provider's id is kept.
            provider_id=("" if result.provider_message_id == message_id else result.provider_message_id or "")[:120],
            sandbox=settings.EMAIL_TEST_MODE,
            last_error="", last_error_detail="")
        _side_effects(email, done)
        _settle_broadcast(email)
        return S.ACCEPTED
    _record_code_error(email, result.error_code)
    if result.temporary and email.attempts < settings.OUTBOX_MAX_ATTEMPTS:
        OutboundEmail.objects.filter(pk=email.pk, status=S.SENDING).update(
            status=S.QUEUED, last_error=result.error_code[:40], last_error_detail=result.error[:300], updated_at=done)
        deliver.apply_async((email.pk,), countdown=backoff_seconds(email.attempts))
        logger.info("outbound email %s will retry: %s", email.pk, result.error_code)
        return S.QUEUED
    return _finish(email, S.FAILED, result.error_code, result.error)


@shared_task(acks_late=True, ignore_result=True)
def deliver(email_id):
    return deliver_now(email_id)


@shared_task(ignore_result=True)
def release_stale():
    """Rows stuck in `sending` (worker crashed mid-hand-over) are not resent: we cannot know whether the server
    accepted them, and a duplicate code email is worse than a missing one the person can request again."""
    cutoff = timezone.now() - STALE_AFTER
    stuck = OutboundEmail.objects.filter(status=S.SENDING, claimed_at__lt=cutoff)
    count = stuck.update(status=S.FAILED, last_error="outcome_unknown", finished_at=timezone.now(),
                         last_error_detail="Worker stopped during hand-over; not resent to avoid duplicates")
    # Rows queued but never picked up (for example the broker was down when they were enqueued) get a new nudge.
    # The cutoff is longer than the longest retry back-off, so a scheduled retry is never brought forward.
    orphan_cutoff = timezone.now() - timedelta(minutes=70)
    for pk in OutboundEmail.objects.filter(status=S.QUEUED, updated_at__lt=orphan_cutoff).values_list("pk", flat=True)[:200]:
        deliver.delay(pk)
    return count


@shared_task(ignore_result=True)
def apply_retention():
    """Delete delivery records after OUTBOX_RETENTION_DAYS, and self-registered people who never confirmed their
    address after AWARENESS_UNVERIFIED_RETENTION_DAYS (nothing else references them)."""
    from apps.people.models import Employee

    now = timezone.now()
    old, _ = OutboundEmail.objects.filter(created_at__lt=now - timedelta(days=settings.OUTBOX_RETENTION_DAYS)).delete()
    stale_people = Employee.objects.filter(
        source=Employee.Source.SELF, email_verified_at__isnull=True,
        created_at__lt=now - timedelta(days=settings.AWARENESS_UNVERIFIED_RETENTION_DAYS),
    ).filter(Q(awareness_participations__isnull=True))
    people, _ = stale_people.delete()
    return {"emails": old, "people": people}


@shared_task(ignore_result=True)
def poll_relay_bounces():
    """Bounces returned to the relay mailbox (authenticated SMTP relay mode only; a no-op otherwise)."""
    from . import relay

    if not relay.configured():
        return 0
    try:
        return relay.poll_bounces()
    except Exception as exc:  # noqa: BLE001 - the mailbox may be briefly unreachable; the next run retries
        logger.warning("relay bounce check failed: %s", type(exc).__name__)
        return 0
