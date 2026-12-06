"""Deliver outbox rows synchronously in tests (the broker is never contacted)."""

from apps.outbox.models import OutboundEmail
from apps.outbox.tasks import deliver_now


def deliver_code_email(code_id):
    email = OutboundEmail.objects.filter(code_id=code_id).first()
    return deliver_now(email.pk) if email else "missing"


def deliver_certificate_email(certificate_id):
    email = OutboundEmail.objects.filter(
        certificate_id=certificate_id,
        kind__in=[OutboundEmail.Kind.CERTIFICATE, OutboundEmail.Kind.CERTIFICATE_REISSUED],
    ).first()
    return deliver_now(email.pk) if email else "missing"


def deliver_all():
    return [deliver_now(pk) for pk in OutboundEmail.objects.filter(status="queued").order_by("pk")
            .values_list("pk", flat=True)]
