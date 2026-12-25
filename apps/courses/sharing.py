"""Making a published course available, after approval. The content is one and the same; only who reaches it differs.

- A general course: open to every employee (the library, where people enrol themselves as an opportunity), or
  assigned to every employee or to named employees, required or optional, with an optional due date and note.
- A course for one employee: assigned to a single existing employee account, never opened in the library, and
  announced to that employee alone by one email, written from the template with the note exactly as the assigner wrote
  it. Repeating the request never sends twice: the request carries its own key and the outbox keeps one row per key.

No account is created and no permission is granted here. The assigner sees names only, which they already see.
"""

import datetime

from django.db import transaction
from django.utils import timezone

from apps.core import audit

from . import assigning, language
from .learning import may_manage, set_library
from .models import Assignment, AssignmentMember, Course
from .services import CourseError


def employees():
    """Employees with an active account, the only people a course can be assigned to here."""
    from apps.people.models import Employee

    return Employee.objects.filter(user__is_active=True, user__is_superuser=False,
                                   employment_status=Employee.EmploymentStatus.ACTIVE).select_related("user")


def _recipient_state(course):
    if not getattr(course, "recipient_email", ""):
        return None
    from . import individual

    try:
        return individual.recipient(course)
    except CourseError:
        return {"name": course.recipient_name, "email": course.recipient_email, "account": False, "language": course.language, "refused": True}


def _snap(course):
    version = course.versions.first()
    if version is None:
        raise CourseError("not_published", 409)
    return version, version.snapshot


def state(course):
    version = course.versions.first()
    ready = language.ready_in(version.snapshot) if version else []
    live = list(course.assignments.filter(ended_at=None).order_by("-created_at"))
    rows = []
    for a in live:
        members = list(a.members.filter(removed_at=None).select_related("employee"))
        sent = None
        if a.personal:
            from apps.outbox.models import OutboundEmail

            mail = OutboundEmail.objects.filter(kind=OutboundEmail.Kind.PERSONAL_COURSE, options__assignment=a.pk).order_by("-id").first()
            sent = {"id": mail.pk, "status": mail.status} if mail else None
        rows.append({"id": a.pk, "personal": a.personal, "everyone": bool(a.rule.get("everyone")), "required": a.required,
                     "due_on": a.due_on.isoformat() if a.due_on else "", "note": a.note, "people": len(members),
                     "names": [m.employee.full_name for m in members][:20], "sent": sent})
    # Unfinished learners still on an earlier version: they move only when someone moves them (learning.move_learners)
    behind = course.enrollments.filter(completed_at=None, version__number__lt=version.number).count() if version else 0
    return {
        "published": version is not None, "version": version.number if version else None, "ready": ready, "behind": behind,
        "first": version.snapshot["course"]["language"] if version else course.language,
        "library": bool(course.library_since), "personal": any(a.personal for a in live), "assignments": rows,
        "recipient": _recipient_state(course),
        "employees": [{"id": e.pk, "name": e.full_name, "language": e.preferred_language} for e in employees().order_by("full_name")],
    }


def _due(value):
    if not value:
        return None
    try:
        due = datetime.date.fromisoformat(value)
    except (TypeError, ValueError):
        raise CourseError("due") from None
    if due < timezone.localdate():
        raise CourseError("due_past")
    return due


@transaction.atomic
def _individual(course):
    return bool(getattr(course, "recipient_email", ""))


def open_library(user, course_id, open_it, request=None):
    course = may_manage(user, course_id)
    if open_it and (_individual(course) or course.assignments.filter(ended_at=None, personal=True).exists()):
        raise CourseError("personal_private", 409)  # a course for one employee never opens to everyone
    return set_library(user, course_id, open_it, request=request)


@transaction.atomic
def assign_general(user, course_id, payload, request=None):
    course = may_manage(user, course_id)
    if _individual(course) or course.assignments.filter(ended_at=None, personal=True).exists():
        raise CourseError("personal_private", 409)
    wanted = [int(x) for x in payload.get("people") or [] if str(x).isdigit()]
    rule = {"everyone": True} if payload.get("everyone") else {"everyone": False, "people": wanted}
    if not rule["everyone"]:
        allowed = set(employees().filter(pk__in=wanted).values_list("pk", flat=True))
        if not allowed or allowed != set(wanted):
            raise CourseError("people_unknown")
    return assigning.assign(user, course.pk, {
        "rule": rule, "required": payload.get("required") is not False, "due_on": payload.get("due_on") or None,
        "note": payload.get("note", ""), "language_policy": "fallback", "keep_adding": bool(rule["everyone"])}, request=request)


def find_employee(person=None, email=""):
    """An employee with an active account, by id or by the exact address of their account. Never creates one."""
    found = employees()
    if person:
        found = found.filter(pk=person) if str(person).isdigit() else found.none()
    else:
        found = found.filter(user__email__iexact=" ".join(str(email or "").split())) if email else found.none()
    employee = found.first()
    if employee is None:
        raise CourseError("employee_unknown")
    return employee


def _recipient_preview(course):
    """The employee as the email will address them, without storing anything: their record if there is one, else an
    unsaved one with the name and address the Administrator gave."""
    from apps.people.models import Employee

    from . import individual

    employee, _ = individual.lookup(course.recipient_email)
    return employee or Employee(full_name=course.recipient_name, email=course.recipient_email, preferred_language=course.language)


def personal_language(course, employee):
    """The language the employee will read the course in, and whether it is the one they prefer."""
    _, snap = _snap(course)
    ready = language.ready_in(snap)
    code = employee.preferred_language if employee.preferred_language in ready else snap["course"]["language"]
    return code, code == employee.preferred_language


def preview(user, course_id, payload):
    """The email exactly as it would be sent, before anything is stored."""
    from . import mail

    course = Course.objects.get(pk=course_id)
    employee = _recipient_preview(course) if _individual(course) else find_employee(payload.get("person"), payload.get("email"))
    code, preferred = personal_language(course, employee)
    rendered = mail.personal_course(course, employee, code, required=_required(payload),
                                    due=_due(payload.get("due_on")), note=_note(payload))
    return {"employee": {"id": employee.pk, "name": employee.full_name}, "language": code, "preferred": preferred,
            "subject": rendered.subject, "html": rendered.html}


def _required(payload):
    return payload.get("required") not in (False, "false", "0", 0)


def _note(payload):
    return " ".join(str(payload.get("note") or "").split())[:400]


@transaction.atomic
def assign_personal(user, course_id, payload, request=None):
    """Assign the course to one employee and queue the single email about it. Returns the email row (and whether it
    is new): a repeated request with the same key returns the first one and sends nothing more."""
    from apps.outbox import service
    from apps.outbox.models import OutboundEmail

    key = str(payload.get("key") or "")
    if not 8 <= len(key) <= 64 or not key.replace("-", "").isalnum():
        raise CourseError("key")
    earlier = OutboundEmail.objects.filter(idempotency_key=f"personal-course:{key}").first()
    if earlier:
        return earlier, False
    course = may_manage(user, course_id)
    if course.library_since:
        raise CourseError("personal_library", 409)  # a course open to everyone cannot be private to one person
    version, snap = _snap(course)
    if _individual(course):
        from . import individual

        if course.assignments.filter(ended_at=None, personal=True).exists():
            raise CourseError("already_sent", 409)  # one training, one employee, one send
        employee = individual.employee_for(course)
    else:
        employee = find_employee(payload.get("person"), payload.get("email"))
    code, _ = personal_language(course, employee)
    due, note = _due(payload.get("due_on")), _note(payload)
    assignment = Assignment.objects.create(
        course=course, version=version, required=_required(payload), rule={"everyone": False, "people": [employee.pk]},
        due_on=due, note=note, language_policy=Assignment.LanguagePolicy.FALLBACK, keep_adding=False, personal=True, created_by=user)
    AssignmentMember.objects.create(assignment=assignment, employee=employee, language=code, reason=[["named", ""]])  # the same reason a general course gives someone chosen by name
    email, created = service.enqueue(OutboundEmail.Kind.PERSONAL_COURSE, to_email=employee.user.email if employee.user_id else employee.email, language=code,
                                     person=employee, idempotency_key=f"personal-course:{key}", options={"assignment": assignment.pk})
    audit.record("course.assigned_personal", request=request, actor=user, target=course, details={
        "assignment": assignment.pk, "version": version.number, "required": assignment.required,
        "due_on": str(due) if due else None, "language": code, "email": email.pk})
    return email, created


@transaction.atomic
def email_status(user, course_id, email_id):
    from apps.outbox.models import OutboundEmail

    may_manage(user, course_id)
    mail = OutboundEmail.objects.filter(pk=email_id, kind=OutboundEmail.Kind.PERSONAL_COURSE).first()
    if mail is None or not Assignment.objects.filter(pk=mail.options.get("assignment"), course_id=course_id).exists():
        raise CourseError("not_found", 404)
    return {"id": mail.pk, "status": mail.status, "error": mail.last_error}
