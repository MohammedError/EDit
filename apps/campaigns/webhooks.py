"""Delivery and bounce events from the email provider (normalised by django-anymail for every ESP).

Webhook URL for providers: <SITE_URL>/webhooks/email/<esp>/tracking/  (basic-auth: ANYMAIL_WEBHOOK_SECRET).
"""

import logging

from anymail.signals import tracking
from django.db import transaction
from django.dispatch import receiver
from django.utils import timezone

from apps.people.models import Employee

from .models import Message

logger = logging.getLogger(__name__)

# Terminal states are never downgraded by late/out-of-order events (e.g. "delivered" after "bounced").
_RANK = {
    Message.Status.PENDING: 0,
    Message.Status.QUEUED: 1,
    Message.Status.SENT: 2,
    Message.Status.DELIVERED: 3,
    Message.Status.FAILED: 4,
    Message.Status.BOUNCED: 4,
}


@receiver(tracking, dispatch_uid="campaigns.tracking")
def handle_tracking(sender, event, esp_name, **kwargs):
    message_id = (event.message_id or "").strip()
    if not message_id:
        return
    with transaction.atomic():
        msg = Message.objects.select_for_update().filter(provider_message_id=message_id).first()
        if msg is None:
            logger.info("Tracking event %s for unknown message id from %s", event.event_type, esp_name)
            return
        now = timezone.now()
        if event.event_type == "delivered":
            new_status = Message.Status.DELIVERED
            msg.delivered_at = event.timestamp or now
        elif event.event_type in ("bounced", "rejected"):
            new_status = Message.Status.BOUNCED
            msg.failed_at = event.timestamp or now
            _suppress(msg, Employee.EmailStatus.BOUNCED, event)
        elif event.event_type == "complained":
            # A spam complaint does not undo delivery, but we must stop emailing this address.
            _suppress(msg, Employee.EmailStatus.COMPLAINED, event)
            return
        elif event.event_type == "failed":
            new_status = Message.Status.FAILED
            msg.failed_at = event.timestamp or now
        else:
            return  # opened/clicked/queued etc. are intentionally not tracked as proof of reading
        if _RANK[new_status] < _RANK[msg.status] or msg.status in (Message.Status.BOUNCED, Message.Status.FAILED):
            return
        msg.status = new_status
        msg.error_code = event.event_type if new_status != Message.Status.DELIVERED else ""
        msg.last_error = (event.description or event.mta_response or "")[:2000] if new_status != Message.Status.DELIVERED else ""
        msg.save()


def _suppress(msg, status, event):
    if msg.employee_id:
        Employee.objects.filter(pk=msg.employee_id, email=msg.recipient_email).update(
            email_status=status, email_status_reason=(event.description or event.mta_response or event.event_type)[:255]
        )
