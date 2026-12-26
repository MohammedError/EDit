"""Enqueue transactional email. The only way the rest of the platform sends mail.

`enqueue` is idempotent on `idempotency_key`: the same event (one certificate, one course made available) can be
enqueued any number of times and produces exactly one row and at most one email. The worker is scheduled only after
the surrounding transaction commits, so a rolled-back request never sends anything.
"""

from django.db import IntegrityError, transaction

from .models import OutboundEmail


def enqueue(kind, *, to_email, language, idempotency_key, person=None, options=None, countdown=0):
    language = language if language in ("ar", "en") else "ar"
    try:
        with transaction.atomic():
            email, created = OutboundEmail.objects.get_or_create(
                idempotency_key=idempotency_key[:120],
                defaults={
                    "kind": kind, "to_email": (to_email or "").strip().lower(), "language": language,
                    "person": person, "options": options or {},
                },
            )
    except IntegrityError:  # a concurrent request created it first
        return OutboundEmail.objects.get(idempotency_key=idempotency_key[:120]), False
    if created:
        schedule(email.pk, countdown=countdown)
    return email, created


def schedule(email_id, countdown=0):
    from . import tasks

    transaction.on_commit(lambda: tasks.deliver.apply_async((email_id,), countdown=countdown))


def suppress(email, reason):
    """Stop emailing an address after a bounce or a permanent failure (the person's record says why)."""
    from apps.people.models import Employee

    if email.person_id:
        Employee.objects.filter(pk=email.person_id).update(email_status=Employee.EmailStatus.BOUNCED,
                                                           email_status_reason=reason[:255])
