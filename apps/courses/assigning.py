"""Assigning a published course to employees, and keeping the record of it.

Publishing fixes what a course says; assigning decides who must (or may) take it. An assignment keeps the rule that
chose people, the version it gave out, and one row per person reached on the day, with the reason and the language
they will read it in. Nothing about it is rewritten later: newcomers are added with their own date, people who stop
matching keep their row, and ending an assignment keeps everything people did.
"""

import datetime

from django.db import transaction
from django.utils import timezone

from apps.core import audit

from . import audience, language
from .learning import may_manage, live_assignments
from .models import Assignment, AssignmentMember, Enrollment
from .services import CourseError


def _language_for(person, ready, first, fallback):
    if person.preferred_language in ready:
        return person.preferred_language
    return first if fallback else None


def preview(course, rule, policy="skip", version=None):
    """What assigning would do, before anything is stored: how many people, in which languages, who is left out and
    why, and what stops it. Lists names only for the assigner, who already sees employee records."""
    version = version or course.versions.first()
    snap = version.snapshot
    ready, first = language.ready_in(snap), snap["course"]["language"]
    fallback = policy == Assignment.LanguagePolicy.FALLBACK
    people = audience.matching(rule)
    found = audience.breakdown(people, ready=ready, fallback=fallback, first=first)
    found["version"] = version.number
    found["ready"] = ready
    begun = dict(Enrollment.objects.filter(course=course, employee__in=people).values_list("employee_id", "completed_at"))
    rows = []
    for person in people.select_related("department", "branch", "job_role").order_by("full_name")[:400]:
        code = _language_for(person, ready, first, fallback)
        rows.append({"id": person.pk, "name": person.full_name, "department": person.department.name if person.department else "",
                     "branch": person.branch.name if person.branch else "", "role": person.job_role.name if person.job_role else "",
                     "language": code, "preferred": person.preferred_language, "left_out": code is None,
                     "began": person.pk in begun, "completed": bool(begun.get(person.pk))})
    found["people"] = rows
    found["completed"] = sum(1 for r in rows if r["completed"])
    found["problems"] = [code for code, bad in (
        ("audience_empty", audience.is_empty(rule)), ("nobody", found["total"] == 0),
        ("all_left_out", found["total"] > 0 and found["left_out"] == found["total"]),
        ("archived", course.archived_at is not None)) if bad]
    return found


def _clean(payload):
    rule = audience.clean(payload.get("rule"))
    policy = payload.get("language_policy") if payload.get("language_policy") in Assignment.LanguagePolicy.values else "skip"
    due = payload.get("due_on") or None
    if due:
        try:
            due = datetime.date.fromisoformat(due)
        except (TypeError, ValueError):
            raise CourseError("due") from None
        if due < timezone.localdate():
            raise CourseError("due_past")
    note = " ".join(str(payload.get("note") or "").split())[:400]
    return rule, policy, due, note


def add_people(assignment, people, ready, first):
    """Add the people not in it yet, each with why they matched and their language. Returns (added, left out)."""
    fallback = assignment.language_policy == Assignment.LanguagePolicy.FALLBACK
    have = set(assignment.members.values_list("employee_id", flat=True))
    fresh = [p for p in people.prefetch_related("groups") if p.pk not in have]
    why = audience.reasons(assignment.rule, fresh)
    rows, left_out = [], 0
    for person in fresh:
        code = _language_for(person, ready, first, fallback)
        if code is None:
            left_out += 1
            continue
        rows.append(AssignmentMember(assignment=assignment, employee=person, language=code, reason=why.get(person.pk, [])))
    AssignmentMember.objects.bulk_create(rows, ignore_conflicts=True)
    return len(rows), left_out


@transaction.atomic
def assign(user, course_id, payload, request=None):
    course = may_manage(user, course_id)
    rule, policy, due, note = _clean(payload)
    if audience.is_empty(rule):
        raise CourseError("audience_empty")
    version = course.versions.first()
    snap = version.snapshot
    assignment = Assignment.objects.create(
        course=course, version=version, required=payload.get("required") is not False, rule=rule, due_on=due,
        note=note, language_policy=policy, remind=payload.get("remind") is True and bool(due),
        keep_adding=payload.get("keep_adding") is not False, created_by=user)
    added, left_out = add_people(assignment, audience.matching(rule), language.ready_in(snap), snap["course"]["language"])
    if not added:
        raise CourseError("nobody")
    audit.record("course.assigned", request=request, actor=user, target=course, details={
        "assignment": assignment.pk, "version": version.number, "required": assignment.required, "rule": rule,
        "due_on": str(due) if due else None, "people": added, "left_out": left_out, "language_policy": policy})
    return assignment, added, left_out


def _held(user, pk):
    assignment = Assignment.objects.select_for_update().select_related("course", "version").filter(pk=pk).first()
    if assignment is None:
        raise CourseError("not_found", 404)
    may_manage(user, assignment.course_id)
    return assignment


@transaction.atomic
def refresh(user, pk, request=None):
    """Add people who match the rule now and did not on the day (new joiners, moves between units)."""
    assignment = _held(user, pk)
    if assignment.ended_at:
        raise CourseError("ended", 409)
    snap = assignment.version.snapshot
    added, left_out = add_people(assignment, audience.matching(assignment.rule), language.ready_in(snap), snap["course"]["language"])
    if added:
        audit.record("course.assignment_refreshed", request=request, actor=user, target=assignment.course,
                     details={"assignment": assignment.pk, "added": added})
    return assignment, added, left_out


@transaction.atomic
def end(user, pk, request=None):
    """Stop the assignment. Nobody new can begin through it; what people did stays, and so do their certificates."""
    assignment = _held(user, pk)
    if not assignment.ended_at:
        assignment.ended_at, assignment.ended_by = timezone.now(), user
        assignment.save(update_fields=["ended_at", "ended_by"])
        audit.record("course.assignment_ended", request=request, actor=user, target=assignment.course,
                     details={"assignment": assignment.pk})
    return assignment


@transaction.atomic
def remove(user, pk, employee_id, request=None):
    """Take one person off an assignment (kept as a row with the date)."""
    assignment = _held(user, pk)
    changed = assignment.members.filter(employee_id=employee_id, removed_at=None).update(removed_at=timezone.now())
    if changed:
        audit.record("course.assignment_member_removed", request=request, actor=user, target=assignment.course,
                     details={"assignment": assignment.pk, "employee": employee_id})
    return assignment


def status_of(member, enrollment, today=None):
    """Where one assigned person stands: completed, overdue, started or not_started."""
    today = today or timezone.localdate()
    if enrollment and enrollment.completed_at:
        return "completed"
    due = member.assignment.due_on
    if member.assignment.required and due and due < today:
        return "overdue"
    return "started" if enrollment else "not_started"


def add_newcomers():
    """For the daily task: everyone who now matches an assignment that keeps adding people. Returns how many."""
    total = 0
    for assignment in live_assignments().filter(keep_adding=True).select_related("version"):
        snap = assignment.version.snapshot
        with transaction.atomic():
            added, _ = add_people(assignment, audience.matching(assignment.rule), language.ready_in(snap), snap["course"]["language"])
        total += added
    return total
