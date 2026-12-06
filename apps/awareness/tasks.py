"""Background delivery of sign-in codes and certificates.

Only the code's database id travels through the queue; the worker re-derives the code from the stored nonce with
the server secret, so the code never sits in Redis or in a log.
"""

import logging

from celery import shared_task
from django.conf import settings
from django.template.loader import render_to_string
from django.utils import timezone, translation

from .models import AwarenessCertificate, EmailCode

logger = logging.getLogger(__name__)


def deliver_code_email(code_id):
    """Send the email for one code. Returns "sent", "skipped", "retry" or "failed"."""
    from apps.campaigns import email_service
    from apps.campaigns.rendering import RenderedEmail

    from . import auth, content

    record = EmailCode.objects.select_related("employee").filter(pk=code_id).first()
    if record is None or not record.is_usable:
        return "skipped"
    if not email_service.sending_allowed():
        # Same gate as campaigns: real sending needs a verified provider; test mode delivers to the sandbox only.
        EmailCode.objects.filter(pk=record.pk).update(send_error="sending_disabled")
        logger.warning("awareness code email %s not sent: provider not verified and test mode is off", record.pk)
        return "failed"
    language = record.requested_language if record.requested_language in ("ar", "en") else "ar"
    minutes = int(auth.CODE_TTL.total_seconds() // 60)
    with translation.override(language):
        context = {
            "lang": language,
            "dir": "rtl" if language == "ar" else "ltr",
            "align": "right" if language == "ar" else "left",
            "name": record.requested_name.split()[0] if record.requested_name else "",
            "code": auth.derive_code(record.nonce),
            "minutes": minutes,
            "title": content.load()["title"][language],
            "company_name": settings.COMPANY_NAME,
            "report_contact": content.report_contact(language),
        }
        subject = translation.gettext("Your code for %(title)s") % {"title": context["title"]}
        html = render_to_string("emails/awareness_code.html", {**context, "subject": subject})
        text = render_to_string("emails/awareness_code.txt", context)
    message, message_id = email_service.build_message(RenderedEmail(subject, text, html, language), record.employee.email)
    result = email_service.send(message, message_id)
    if result.ok:
        EmailCode.objects.filter(pk=record.pk).update(sent_at=timezone.now(), send_error="")
        return "sent"
    EmailCode.objects.filter(pk=record.pk).update(send_error=result.error_code[:40])
    # Log the failure class only: never the address or the code.
    logger.warning("awareness code email %s failed: %s", record.pk, result.error_code)
    return "retry" if result.temporary else "failed"


@shared_task(bind=True, max_retries=3, acks_late=True)
def send_code_email(self, code_id):
    outcome = deliver_code_email(code_id)
    if outcome == "retry":
        raise self.retry(countdown=10 * (self.request.retries + 1))
    return outcome


def deliver_certificate_email(certificate_id):
    """Email a valid certificate to its holder, PDF attached. Returns "sent", "skipped", "retry" or "failed"."""
    from apps.campaigns import email_service
    from apps.campaigns.rendering import RenderedEmail

    from . import content
    from .certificate_pdf import render_certificate, verify_url

    cert = (AwarenessCertificate.objects.select_related("participation__employee")
            .filter(pk=certificate_id, status=AwarenessCertificate.Status.VALID).first())
    if cert is None or cert.emailed_at is not None:
        return "skipped"
    if not email_service.sending_allowed():
        logger.warning("certificate email %s not sent: provider not verified and test mode is off", cert.pk)
        return "failed"
    language = cert.language if cert.language in ("ar", "en") else "ar"
    with translation.override(language):
        title = cert.title_for(language)
        context = {
            "lang": language,
            "dir": "rtl" if language == "ar" else "ltr",
            "align": "right" if language == "ar" else "left",
            "name": cert.holder_name.split()[0],
            "title": title,
            "certificate_id": cert.public_id,
            "verify_url": verify_url(cert),
            "frontend_url": settings.AWARENESS_FRONTEND_URL,
            "company_name": settings.COMPANY_NAME,
            "report_contact": content.report_contact(language),
        }
        subject = translation.gettext("Your certificate: %(title)s") % {"title": title}
        html = render_to_string("emails/awareness_certificate.html", {**context, "subject": subject})
        text = render_to_string("emails/awareness_certificate.txt", context)
    message, message_id = email_service.build_message(
        RenderedEmail(subject, text, html, language), cert.participation.employee.email)
    message.attach(f"certificate-{cert.public_id}-{language}.pdf", render_certificate(cert, language), "application/pdf")
    result = email_service.send(message, message_id)
    if result.ok:
        AwarenessCertificate.objects.filter(pk=cert.pk).update(emailed_at=timezone.now())
        return "sent"
    logger.warning("certificate email %s failed: %s", cert.pk, result.error_code)
    return "retry" if result.temporary else "failed"


@shared_task(bind=True, max_retries=5, acks_late=True)
def send_certificate_email(self, certificate_id):
    outcome = deliver_certificate_email(certificate_id)
    if outcome == "retry":
        raise self.retry(countdown=60 * (self.request.retries + 1))
    return outcome
