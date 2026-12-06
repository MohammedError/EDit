"""Compatibility names for the earlier delivery tasks.

Sign-in codes, welcome messages and certificates are now sent through the transactional outbox (`apps.outbox`),
which owns retries, idempotency and delivery tracking. Messages that were already sitting in the Celery queue under
these task names when the platform was upgraded are routed to the outbox instead of being dropped.
"""

from celery import shared_task


@shared_task(ignore_result=True)
def send_code_email(code_id):
    from apps.outbox import service
    from apps.outbox.models import OutboundEmail

    from .models import EmailCode

    record = EmailCode.objects.select_related("employee").filter(pk=code_id).first()
    if record is None or not record.is_usable:
        return "skipped"
    kind = OutboundEmail.Kind.SIGNIN_CODE if record.employee.email_verified_at else OutboundEmail.Kind.VERIFY_CODE
    service.enqueue(kind, to_email=record.employee.email, language=record.requested_language,
                    idempotency_key=f"code:{record.pk}", person=record.employee, code=record)
    return "queued"


@shared_task(ignore_result=True)
def send_certificate_email(certificate_id):
    from apps.outbox import service
    from apps.outbox.models import OutboundEmail

    from .models import AwarenessCertificate

    cert = (AwarenessCertificate.objects.select_related("participation__employee")
            .filter(pk=certificate_id, status=AwarenessCertificate.Status.VALID).first())
    if cert is None:
        return "skipped"
    employee = cert.participation.employee
    service.enqueue(OutboundEmail.Kind.CERTIFICATE, to_email=employee.email, language=cert.language,
                    idempotency_key=f"certificate:{cert.pk}", person=employee, certificate=cert)
    return "queued"
