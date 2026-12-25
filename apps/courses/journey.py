"""A learner's own journey: dated milestones read from records the platform already keeps (docs/academy/experience/
decisions.md, D3). Nothing is inferred beyond those records: no skills, no levels, no streaks, no comparison with
anyone. Only the person themselves sees it; nobody else's journey is ever reachable from it.

Sources, each a fact with its own date:
- joined: the account was created (User.date_joined)
- started, completed, passed: Enrollment.started_at, completed_at, passed_at (with the score it recorded)
- certificate: a valid CourseCertificate (issued_at, its shown number)
- returned: the first lesson opened or question answered after at least BREAK_DAYS without either (LessonVisit.opened_at,
  Attempt.created_at). A lesson is recorded as opened only the first time, so a return to a lesson opened before shows
  in its answers.
"""

import datetime

from django.utils import timezone

from . import covers, language

BREAK_DAYS = 14


def milestones(employee):
    """[(kind, when, details)] oldest first. details: course title and art when it belongs to a course, plus what
    the kind needs (score, certificate number, days away)."""
    from .models import Attempt, CourseCertificate, Enrollment, LessonVisit

    found = []
    user = employee.user
    if user is not None and user.date_joined:
        found.append(("joined", user.date_joined, {}))
    about = {}
    for enrollment in Enrollment.objects.filter(employee=employee).select_related("version", "course"):
        raw = enrollment.version.snapshot
        snap = language.snapshot_in(raw, enrollment.language or raw["course"]["language"])
        course = {"title": snap["course"]["title"], "art": covers.of(snap["course"]), "language": snap["course"]["language"],
                  "course_id": str(enrollment.course_id)}
        about[enrollment.pk] = course
        found.append(("started", enrollment.started_at, course))
        if enrollment.completed_at:
            found.append(("completed", enrollment.completed_at, course))
        if enrollment.passed_at:
            found.append(("passed", enrollment.passed_at, {**course, "score": enrollment.score}))
    for certificate in CourseCertificate.objects.filter(enrollment__employee=employee, status="valid"):
        course = about.get(certificate.enrollment_id, {"title": certificate.title, "art": certificate.cover})
        found.append(("certificate", certificate.issued_at, {**course, "number": certificate.shown_id}))
    moments = sorted([*LessonVisit.objects.filter(enrollment__employee=employee).values_list("opened_at", "enrollment_id"),
                      *Attempt.objects.filter(enrollment__employee=employee).values_list("created_at", "enrollment_id")])
    for (before, _), (after, enrollment_id) in zip(moments, moments[1:]):
        away = (after - before).days
        if away >= BREAK_DAYS:
            found.append(("returned", after, {**about.get(enrollment_id, {}), "days": away}))
    found.sort(key=lambda m: m[1])
    return found


def summary(employee, found=None):
    """The few numbers worth saying about the whole journey, all counted from the milestones themselves."""
    found = milestones(employee) if found is None else found
    kinds = [kind for kind, _, _ in found]
    first = found[0][1] if found else None
    return {"since": first, "started": kinds.count("started"), "completed": kinds.count("completed"),
            "certificates": kinds.count("certificate"), "days": (timezone.now() - first).days if first else 0}


def by_month(found):
    """Newest month first, newest milestone first inside it: a journey is read from where one stands now."""
    months = {}
    for kind, when, details in reversed(found):
        local = timezone.localtime(when)
        months.setdefault(datetime.date(local.year, local.month, 1), []).append((kind, local, details))
    return list(months.items())
