from celery import shared_task
from django.utils import timezone

from .models import Mailing


@shared_task(ignore_result=True)
def dispatch(mailing_id):
    from .services import dispatch_now

    return dispatch_now(mailing_id)


@shared_task(ignore_result=True)
def dispatch_due():
    """Every minute: whatever has reached its time, including anything a lost task left behind."""
    from .services import dispatch_now

    due = Mailing.objects.filter(status=Mailing.Status.SCHEDULED, scheduled_for__lte=timezone.now()).values_list("pk", flat=True)
    return sum(dispatch_now(pk) for pk in list(due))
