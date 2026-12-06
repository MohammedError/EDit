"""Background delivery of sign-in codes.

Only the code's database id travels through the queue; the worker re-derives the code from the stored nonce with
the server secret, so the code never sits in Redis or in a log.
"""

import logging

from celery import shared_task
from django.conf import settings
from django.template.loader import render_to_string
from django.utils import timezone, translation

from .models import EmailCode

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
