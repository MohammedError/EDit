from celery import shared_task
from django.conf import settings

from . import services


@shared_task(bind=True, rate_limit=settings.EMAIL_RATE_LIMIT, max_retries=None, acks_late=True)
def send_message(self, message_id):
    retry_in = services.deliver(message_id)
    if retry_in is not None:
        raise self.retry(countdown=retry_in)


@shared_task
def dispatch_due_campaigns():
    services.dispatch_due()
