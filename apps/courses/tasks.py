from datetime import timedelta

from celery import shared_task
from django.utils import timezone

REMIND_BEFORE = (3, 0)  # days before the due date


@shared_task(ignore_result=True)
def send_reminders():
    """Once a day: remind people who have not completed a required assignment that is due in three days or today, when
    whoever assigned it asked for reminders. The outbox key makes a second run on the same day harmless."""
    from apps.outbox import service
    from apps.outbox.models import OutboundEmail
    from apps.people.models import Employee

    from .learning import _current, live_assignments

    today, sent = timezone.localdate(), 0
    for days in REMIND_BEFORE:
        due = today + timedelta(days=days)
        for assignment in live_assignments().filter(remind=True, required=True, due_on=due):
            finished = assignment.course.enrollments.exclude(completed_at=None).values("employee_id")
            people = _current(Employee.objects.filter(course_assignments__assignment=assignment, course_assignments__removed_at=None))
            for employee in people.exclude(pk__in=finished).distinct().iterator():
                _, created = service.enqueue(
                    OutboundEmail.Kind.COURSE_REMINDER, to_email=employee.email, language=employee.preferred_language, person=employee,
                    idempotency_key=f"course-reminder:{assignment.course_id}:{due}:{days}:{employee.pk}", options={"course": str(assignment.course_id)})
                sent += created
    return sent


@shared_task(ignore_result=True)
def add_newcomers():
    """Once a day: people who joined or moved into a unit get the training assigned to it, each on their own date."""
    from .assigning import add_newcomers as run

    return run()
