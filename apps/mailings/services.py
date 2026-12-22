"""Who a message reaches, whether it may go, and sending it. Counted the same way on the page, at confirmation and at the
moment of sending, so the number someone agrees to is the number that was true."""

from datetime import timedelta

from django.conf import settings
from django.db import transaction
from django.db.models import Q
from django.utils import timezone

from apps.core import audit
from apps.courses import learning
from apps.courses.models import CourseInvite
from apps.outbox import service as outbox
from apps.outbox.models import OutboundEmail
from apps.people.models import Employee

from .models import Mailing, Recipient

K = Mailing.Kind
OUTBOX_KIND = {
    K.INVITE: OutboundEmail.Kind.COURSE_INVITE, K.ASSIGN: OutboundEmail.Kind.COURSE_ASSIGNED, K.CONTINUE: OutboundEmail.Kind.COURSE_CONTINUE,
    K.DUE: OutboundEmail.Kind.COURSE_REMINDER, K.RESULT: OutboundEmail.Kind.COURSE_RESULT, K.NOTICE: OutboundEmail.Kind.NOTICE,
}
QUIET_DAYS = 3  # "continue" is for people who started and have not been back for this long
REST_DAYS = 2
TYPE_THE_NUMBER_FROM = 20  # from this many people, the count is typed and not only clicked
NOT_SENT = ("failed", "blocked", "cancelled")
# Failures another attempt can mend. A refused or suppressed address can't be, and `outcome_unknown` might be a duplicate.
MENDABLE = Q(last_error__in=["connection", "network", "not_accepted", "daily_cap", "sending_disabled", "graph_network"]) | Q(
    last_error__startswith="smtp_4") | Q(last_error__startswith="api_5") | Q(last_error="api_429")


class MailingError(Exception):
    def __init__(self, code, **values):
        super().__init__(code)
        self.code, self.values = code, values


def opening_of(course_id):
    """Who the course is assigned to now, and its due date (None when no live assignment reaches anyone)."""
    return learning.reach_of(course_id)


def _in_scope(people, mailing):
    if mailing.scope == "departments":
        return people.filter(department__in=mailing.departments.all())
    if mailing.scope == "branches":
        return people.filter(branch__in=mailing.branches.all())
    if mailing.scope == "groups":
        return people.filter(groups__in=mailing.groups.all()).distinct()
    return people


def concerned(kind, opening):
    """The people a kind of message is for. Course messages never go to someone the course is not open to."""
    if kind == K.NOTICE:
        return Employee.objects.filter(source__in=Employee.ACADEMY_SOURCES, employment_status=Employee.EmploymentStatus.ACTIVE).exclude(
            account_status=Employee.AccountStatus.DISABLED)
    if opening is None or (kind == K.DUE and opening.due_on is None):
        return Employee.objects.none()
    people, taken = opening.people, opening.course.enrollments.all()
    if kind in (K.INVITE, K.ASSIGN):
        return people.exclude(pk__in=taken.values("employee_id"))
    if kind == K.CONTINUE:
        quiet = timezone.now() - timedelta(days=QUIET_DAYS)
        return people.filter(pk__in=taken.filter(completed_at=None, last_activity_at__lt=quiet).values("employee_id"))
    if kind == K.DUE:
        return people.exclude(pk__in=taken.exclude(completed_at=None).values("employee_id"))
    return people.filter(pk__in=taken.exclude(completed_at=None).filter(passed_at=None).values("employee_id"))


def audience(mailing):
    """{people, reachable, unreachable, resting}: who it goes to, and how many are left out and why."""
    opening = opening_of(mailing.course_id) if mailing.course_id else None
    everyone = _in_scope(concerned(mailing.kind, opening), mailing)
    reachable = everyone.filter(email_status=Employee.EmailStatus.OK).exclude(email="")
    to, resting = reachable, 0
    if mailing.rest and mailing.course_id:
        recent = OutboundEmail.objects.filter(options__course=str(mailing.course_id), person__isnull=False,
                                              created_at__gte=timezone.now() - timedelta(days=REST_DAYS)).exclude(status__in=NOT_SENT)
        to = reachable.exclude(pk__in=recent.values("person_id"))
        resting = reachable.count() - to.count()
    return {"opening": opening, "people": to.order_by("full_name"), "count": to.count(), "resting": resting,
            "unreachable": everyone.count() - reachable.count()}


def problems(mailing, found):
    """Why it cannot go yet, as (code, values), in the order they are put right."""
    out = []
    if mailing.kind != K.NOTICE:
        if mailing.course_id is None:
            return [("course", {})]
        if found["opening"] is None:
            return [("closed", {})]
        if mailing.kind == K.DUE and found["opening"].due_on is None:
            return [("no_due", {})]
    if mailing.scope != "all" and not getattr(mailing, mailing.scope).exists():
        out.append(("units", {}))
    if mailing.kind == K.NOTICE:
        if not any([mailing.subject_ar and mailing.note_ar, mailing.subject_en and mailing.note_en]):
            out.append(("words", {}))
        else:
            for code in ("ar", "en"):
                n = found["people"].filter(preferred_language=code).count()
                if n and not (getattr(mailing, f"subject_{code}") and getattr(mailing, f"note_{code}")):
                    out.append((f"words_{code}", {"n": n}))
    if not found["count"] and not out:
        out.append(("nobody", {}))
    return out


def over_cap(count):
    """How many would be held back by the daily ceiling if this went now."""
    used = OutboundEmail.objects.filter(accepted_at__gte=timezone.now() - timedelta(days=1)).count()
    return max(0, count - max(0, settings.OUTBOX_DAILY_LIMIT - used))


def options_for(mailing):
    options = {"mailing": str(mailing.pk)}
    if mailing.course_id:
        options["course"] = str(mailing.course_id)
    return options


@transaction.atomic
def confirm(mailing_id, user, *, count, when=None, request=None):
    """Agree to send: `count` is the number the sender saw. If it has changed they are asked again."""
    mailing = Mailing.objects.select_for_update().get(pk=mailing_id)
    if mailing.status != Mailing.Status.DRAFT:
        raise MailingError("not_draft")
    found = audience(mailing)
    trouble = problems(mailing, found)
    if trouble:
        raise MailingError(trouble[0][0], **trouble[0][1])
    if count != found["count"]:
        raise MailingError("count_changed", n=found["count"])
    if when and when <= timezone.now():
        raise MailingError("past")
    mailing.status, mailing.scheduled_for = Mailing.Status.SCHEDULED, when or timezone.now()
    mailing.confirmed_by, mailing.confirmed_count = user, count
    mailing.save()
    audit.record("mailing.confirmed", request=request, actor=user, target=mailing,
                 details={"kind": mailing.kind, "people": count, "at": mailing.scheduled_for.isoformat()})
    if not when:
        from .tasks import dispatch

        transaction.on_commit(lambda: dispatch.delay(str(mailing.pk)))
    return mailing


@transaction.atomic
def dispatch_now(mailing_id):
    """Hand every email to the outbox, once. The row lock and the status make a second run do nothing."""
    mailing = Mailing.objects.select_for_update(of=("self",)).select_related("course").filter(
        pk=mailing_id, status=Mailing.Status.SCHEDULED, scheduled_for__lte=timezone.now()).first()
    if mailing is None:
        return 0
    found = audience(mailing)
    trouble = problems(mailing, found)
    if trouble:  # the course closed, or everyone finished, while it waited
        mailing.status, mailing.cancel_reason = Mailing.Status.CANCELLED, trouble[0][0]
        mailing.save(update_fields=["status", "cancel_reason", "updated_at"])
        audit.record("mailing.cancelled", actor=mailing.confirmed_by, target=mailing, details={"reason": mailing.cancel_reason})
        return 0
    sent = 0
    for person in found["people"]:
        email, _ = outbox.enqueue(OUTBOX_KIND[mailing.kind], to_email=person.email, language=person.preferred_language, person=person,
                                  idempotency_key=f"mailing:{mailing.pk}:{person.pk}", options=options_for(mailing))
        Recipient.objects.get_or_create(mailing=mailing, employee=person, defaults={"email": email})
        sent += 1
    if mailing.kind in (K.INVITE, K.ASSIGN):  # so the Studio knows they have been told
        CourseInvite.objects.bulk_create([CourseInvite(course=mailing.course, employee_id=pk) for pk in
                                          mailing.recipients.values_list("employee_id", flat=True)], ignore_conflicts=True)
    mailing.status, mailing.sent_at = Mailing.Status.SENT, timezone.now()
    mailing.save(update_fields=["status", "sent_at", "updated_at"])
    audit.record("mailing.sent", actor=mailing.confirmed_by, target=mailing, details={"people": sent})
    return sent


@transaction.atomic
def back_to_draft(mailing_id, user, request=None):
    mailing = Mailing.objects.select_for_update().get(pk=mailing_id)
    if mailing.status != Mailing.Status.SCHEDULED:
        raise MailingError("too_late")
    mailing.status, mailing.scheduled_for, mailing.confirmed_by, mailing.confirmed_count = Mailing.Status.DRAFT, None, None, None
    mailing.save()
    audit.record("mailing.unscheduled", request=request, actor=user, target=mailing)
    return mailing


def mendable(mailing):
    return OutboundEmail.objects.filter(mailing_row__mailing=mailing, status__in=["failed", "blocked"]).filter(MENDABLE)


@transaction.atomic
def retry(mailing, user, request=None):
    """Try again only where nothing was sent and the reason can pass. The same row is used, so nobody gets two."""
    ids = list(mendable(mailing).select_for_update(of=("self",)).values_list("pk", flat=True))
    OutboundEmail.objects.filter(pk__in=ids).update(status="queued", attempts=0, last_error="", last_error_detail="", finished_at=None, updated_at=timezone.now())
    for pk in ids:
        outbox.schedule(pk)
    if ids:
        audit.record("mailing.retried", request=request, actor=user, target=mailing, details={"people": len(ids)})
    return len(ids)


def send_test(mailing, user, language):
    """One copy to the sender's own address, marked as a test."""
    email, _ = outbox.enqueue(OUTBOX_KIND[mailing.kind], to_email=user.email, language=language,
                              idempotency_key=f"mailing-test:{mailing.pk}:{user.pk}:{timezone.now().timestamp()}", options={**options_for(mailing), "test": user.pk})
    return email


def suggestions():
    """What is worth sending today, from what has really happened in the open courses. Nothing is sent by itself."""
    out, today = [], timezone.localdate()
    reaches = sorted((learning.Reach(c) for c in learning.assigned_courses()[:30]), key=lambda r: (r.due_on is None, r.due_on or today))
    for opening in reaches:
        for kind in (K.DUE, K.CONTINUE, K.RESULT, K.INVITE):
            if kind == K.DUE and not (opening.due_on and today <= opening.due_on <= today + timedelta(days=7)):
                continue
            n = audience(Mailing(kind=kind, course=opening.course))["count"]
            if n:
                out.append({"kind": kind, "course": opening.course, "count": n, "due": opening.due_on})
                break  # one thing at a time for each course
    return out[:6]
