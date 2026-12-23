"""Training seen from the company: who has been assigned what, whether it is done, and assigning it.

Assigning needs `assign_course` (whoever runs training, never a plain author). Seeing people's progress needs
`view_course_results`. An author sees counts in the Studio and nothing here.
"""

import datetime
import json

from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db.models import Count, Max, Q
from django.http import Http404, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.formats import date_format
from django.views.decorators.http import require_GET, require_POST

from apps.accounts.roles import permission_required_403
from apps.people.models import Employee

from . import assigning, audience, covers, language, learning
from .models import Assignment, AssignmentMember, Course, CourseCertificate, CourseVersion, Enrollment
from .services import CourseError
from .strings import count, strings
from .views import page_language

VIEW, ASSIGN = "courses.view_course_results", "courses.assign_course"
STATUSES = ("not_started", "started", "overdue", "completed")


def _t():
    return strings(page_language())


def _day(value):
    return date_format(value, "j F Y") if value else ""


def why(reason, t):
    """A person's reason for an assignment in words, from the facts that matched (never invented)."""
    parts = []
    for kind, label in reason or []:
        if kind == "everyone":
            parts.append(t["why_everyone"])
        elif kind in ("named", "people"):  # "people" was written for courses sent to one employee before 23 December 2026
            parts.append(t["why_named"])
        elif kind == "joined":
            parts.append(t["why_joined"])
        elif f"why_{kind}" in t:
            parts.append(t[f"why_{kind}"].replace("{name}", label))
        # a reason this version does not know is left out: the home page must never fail over a sentence
    return t["why_join"].join(dict.fromkeys(parts))


# ---- The company view ---------------------------------------------------------------------------------------------

def _required_pairs():
    """(member, enrollment or None) for every live required assignment, one per person and course (the earliest due)."""
    members = AssignmentMember.objects.filter(
        removed_at=None, assignment__in=learning.live_assignments().filter(required=True),
        employee__in=audience.staff()).select_related("assignment", "employee__department", "employee__branch", "employee__job_role")
    best = {}
    for member in members:
        key = (member.employee_id, member.assignment.course_id)
        due = member.assignment.due_on or datetime.date.max
        if key not in best or due < (best[key].assignment.due_on or datetime.date.max):
            best[key] = member
    enrolled = {(e.employee_id, e.course_id): e for e in Enrollment.objects.filter(
        employee_id__in={k[0] for k in best}, course_id__in={k[1] for k in best})}
    return [(m, enrolled.get(key)) for key, m in best.items()]


def _share(done, total):
    return done * 100 // total if total else 0


@permission_required_403(VIEW)
@require_GET
def overview(request):
    t, today = _t(), timezone.localdate()
    pairs = _required_pairs()
    tally = dict.fromkeys(STATUSES, 0)
    units = {kind: {} for kind in ("departments", "branches", "roles")}
    by_course, late = {}, []
    for member, enrollment in pairs:
        status = assigning.status_of(member, enrollment, today)
        tally[status] += 1
        person = member.employee
        for kind, unit in (("departments", person.department), ("branches", person.branch), ("roles", person.job_role)):
            row = units[kind].setdefault(unit.name if unit else None, [0, 0])
            row[0] += status == "completed"
            row[1] += 1
        row = by_course.setdefault(member.assignment.course_id, {"course": member.assignment.course, "done": 0, "total": 0, "late": 0})
        row["done"] += status == "completed"
        row["total"] += 1
        row["late"] += status == "overdue"
        if status == "overdue":
            late.append({"name": person.full_name, "course": member.assignment.course.title, "due": _day(member.assignment.due_on),
                         "days": (today - member.assignment.due_on).days, "started": enrollment is not None,
                         "url": reverse("assignments:assignment", args=[member.assignment_id])})
    total = len(pairs)
    breakdown = []
    for kind in ("departments", "branches", "roles"):
        rows = [{"name": name or t["unit_none"], "done": d, "total": n, "share": _share(d, n), "none": name is None}
                for name, (d, n) in units[kind].items()]
        if any(not r["none"] for r in rows):
            breakdown.append({"kind": kind, "label": t[f"by_{kind}"], "rows": sorted(rows, key=lambda r: (r["none"], r["share"], r["name"]))})
    courses = sorted(({**row, "share": _share(row["done"], row["total"]), "painted": row["done"] / row["total"],
                       "art": covers.known(row["course"].cover) or covers.default_for(row["course"].pk)}
                      for row in by_course.values()), key=lambda r: r["share"])
    assignments = learning.live_assignments().select_related("course", "created_by").annotate(
        people=Count("members", filter=Q(members__removed_at=None)))[:12]
    published = Course.objects.filter(archived_at=None).annotate(latest=Max("versions__number")).filter(latest__gte=1).order_by("title")
    ctx = {
        "t": t, "total": total, "tally": tally, "segments": _segments(tally, total), "share": _share(tally["completed"], total), "breakdown": breakdown,
        "courses": courses, "late": sorted(late, key=lambda r: -r["days"])[:40],
        "certificates": CourseCertificate.objects.filter(status=CourseCertificate.Status.VALID).count(),
        "assignments": [{"a": a, "line": _rule_line(a.rule, t), "when": _day(timezone.localtime(a.created_at)), "due": _day(a.due_on)} for a in assignments],
        "published": published, "can_assign": request.user.has_perm(ASSIGN),
        "library": [{"course": c, "open": c.library_since is not None,
                     "since_line": t["lib_is_open"].replace("{date}", _day(timezone.localtime(c.library_since))) if c.library_since else "",
                     "enrolled": count(t["lib_enrolled_count"], c.enrollments.count()) if c.enrollments.exists() else ""}
                    for c in published] if request.user.is_superuser else None,
    }
    return render(request, "courses/training/overview.html", ctx)


@require_POST
def library(request, course_id):
    """The Administrator opens or closes a published course in the library."""
    if not request.user.is_authenticated or not request.user.is_superuser:
        raise PermissionDenied
    try:
        from . import sharing

        sharing.open_library(request.user, course_id, request.POST.get("open") == "1", request=request)
    except CourseError as exc:
        raise Http404 from exc
    from django.conf import settings

    if settings.CONSOLE_FOCUS:
        return redirect(f"{reverse('studio:courses')}#course-{course_id}")
    return redirect(f"{reverse('assignments:overview')}#library")


def _segments(tally, total):
    """The bar of statuses as SVG rectangles (percent positions), in reading order: done first."""
    found, x = [], 0.0
    for key in ("completed", "started", "not_started", "overdue"):
        if tally.get(key) and total:
            w = tally[key] * 100 / total
            found.append({"key": key, "x": f"{x:.3f}", "w": f"{w:.3f}"})
            x += w
    return found


def _rule_line(rule, t):
    """A rule in one sentence, with the units as they are named today."""
    rule, names = audience.clean(rule), audience.labels(rule)
    parts = [t["rule_everyone"]] if rule["everyone"] else []
    for kind in audience.UNITS:
        chosen = [names[kind][pk] for pk in rule[kind] if pk in names[kind]]
        if chosen:
            parts.append(t[f"rule_{kind}"].replace("{names}", t["list_or"].join(chosen)))
    if rule["joined_within"]:
        parts.append(t["rule_joined"].replace("{n}", str(rule["joined_within"])))
    line = t["rule_and"].join(parts)
    if rule["people"]:
        line = (line + t["rule_plus"] if line else "") + count(t["count_named"], len(rule["people"]))
    if rule["except"]:
        line += t["rule_except"].replace("{n}", str(len(rule["except"])))
    return line or t["rule_nobody"]


# ---- Assigning -----------------------------------------------------------------------------------------------------

@permission_required_403(ASSIGN)
@require_GET
def new(request, course_id):
    t = _t()
    course = get_object_or_404(Course, pk=course_id, archived_at=None)
    version = course.versions.first()
    if version is None:
        messages.error(request, t["error_not_published"])
        return redirect("assignments:overview")
    snap = version.snapshot
    config = {
        "options": audience.options(), "intended": audience.clean(course.intended),
        "ready": language.ready_in(snap), "first": snap["course"]["language"], "version": version.number,
        "urls": {"preview": reverse("assignments:preview", args=[course.pk]), "people": reverse("assignments:people"),
                 "create": reverse("assignments:create", args=[course.pk])},
        "strings": {k: v for k, v in t.items() if k.startswith(("as_", "why_", "count_", "by_", "lang_", "problem_"))},
        "today": timezone.localdate().isoformat(), "language": page_language(),
    }
    seen = language.snapshot_in(snap, page_language())
    return render(request, "courses/training/assign.html", {
        "t": t, "course": course, "title": seen["course"]["title"], "version": version, "config": config,
        "art": covers.known(course.cover) or covers.default_for(course.pk), "languages": [t[f"lang_{c}"] for c in language.ready_in(snap)],
        "earlier": course.assignments.filter(ended_at=None).annotate(people=Count("members", filter=Q(members__removed_at=None))),
    })


def _json(request):
    try:
        body = json.loads(request.body or b"{}")
    except ValueError:
        body = {}
    return body if isinstance(body, dict) else {}


@permission_required_403(ASSIGN)
@require_POST
def preview(request, course_id):
    course = get_object_or_404(Course, pk=course_id)
    if not course.versions.exists():
        return JsonResponse({"error": "not_published"}, status=409)
    body = _json(request)
    return JsonResponse(assigning.preview(course, body.get("rule"), body.get("language_policy", "skip")))


@permission_required_403(ASSIGN)
@require_POST
def create(request, course_id):
    t = _t()
    try:
        assignment, added, left_out = assigning.assign(request.user, course_id, _json(request), request)
    except CourseError as exc:
        return JsonResponse({"error": exc.code, "message": t.get(f"error_{exc.code}", t["error_generic"])}, status=exc.status)
    messages.success(request, count(t["as_done"], added) + (" " + count(t["as_done_left_out"], left_out) if left_out else ""))
    return JsonResponse({"url": reverse("assignments:assignment", args=[assignment.pk])})


@permission_required_403(ASSIGN)
@require_GET
def people(request):
    """Named people for an assignment, found by name or address. Only active roster staff."""
    query = " ".join(request.GET.get("q", "").split())[:80]
    if len(query) < 2:
        return JsonResponse({"people": []})
    found = audience.staff().filter(Q(full_name__icontains=query) | Q(email__icontains=query)).select_related("department", "job_role")[:12]
    return JsonResponse({"people": [{"id": p.pk, "name": p.full_name,
                                     "unit": " ".join(x for x in (p.job_role.name if p.job_role else "", p.department.name if p.department else "") if x)}
                                    for p in found]})


# ---- One assignment -------------------------------------------------------------------------------------------------

@permission_required_403(VIEW)
@require_GET
def assignment(request, pk):
    t, today = _t(), timezone.localdate()
    found = get_object_or_404(Assignment.objects.select_related("course", "version", "created_by", "ended_by"), pk=pk)
    members = list(found.members.select_related("employee__department", "employee__branch", "employee__job_role").order_by("employee__full_name"))
    enrolled = {e.employee_id: e for e in Enrollment.objects.filter(course=found.course, employee_id__in=[m.employee_id for m in members])}
    rows, tally = [], dict.fromkeys(STATUSES, 0)
    for m in members:
        e = enrolled.get(m.employee_id)
        status = "removed" if m.removed_at else assigning.status_of(m, e, today)
        if status in tally:
            tally[status] += 1
        rows.append({"m": m, "e": e, "status": status, "status_text": t[f"st_{status}"], "why": why(m.reason, t),
                     "language": t[f"lang_{m.language}"], "when": _day(timezone.localtime(e.completed_at)) if e and e.completed_at else "",
                     "url": reverse("course_results:person", args=[found.course_id, e.pk]) if e else ""})
    wanted = request.GET.get("status", "")
    shown = [r for r in rows if r["status"] == wanted] if wanted in (*STATUSES, "removed") else rows
    active = sum(tally.values())
    page = Paginator(shown, 60).get_page(request.GET.get("page"))
    newcomers = 0 if found.ended_at else audience.matching(found.rule).exclude(pk__in=[m.employee_id for m in members]).count()
    ctx = {
        "t": t, "a": found, "rule": _rule_line(found.rule, t), "page": page, "tally": tally, "active": active, "wanted": wanted,
        "share": _share(tally["completed"], active), "painted": tally["completed"] / active if active else 0, "due": _day(found.due_on), "when": _day(timezone.localtime(found.created_at)),
        "languages": [t[f"lang_{c}"] for c in language.ready_in(found.version.snapshot)], "newcomers": newcomers,
        "latest": found.course.versions.values_list("number", flat=True).first(),
        "behind": Enrollment.objects.filter(course=found.course, completed_at=None).exclude(
            version__number=found.course.versions.values_list("number", flat=True).first()).count(),
        "filters": [{"value": s, "label": t[f"st_{s}"], "n": tally.get(s, 0), "current": s == wanted} for s in STATUSES],
        "can_assign": request.user.has_perm(ASSIGN),
        "art": covers.known(found.course.cover) or covers.default_for(found.course.pk),
    }
    return render(request, "courses/training/assignment.html", ctx)


@permission_required_403(ASSIGN)
@require_POST
def act(request, pk):
    t, action = _t(), request.POST.get("action")
    try:
        if action == "refresh":
            _, added, left_out = assigning.refresh(request.user, pk, request)
            messages.success(request, count(t["as_done"], added) if added else t["as_nobody_new"])
        elif action == "end":
            assigning.end(request.user, pk, request)
            messages.success(request, t["as_ended"])
        elif action == "move":
            found = get_object_or_404(Assignment, pk=pk)
            learning.move_learners(request.user, found.course_id, request)
            messages.success(request, t["as_moved"])
        elif action == "remove" and request.POST.get("employee", "").isdigit():
            assigning.remove(request.user, pk, int(request.POST["employee"]), request)
            messages.success(request, t["as_removed"])
    except CourseError as exc:
        messages.error(request, t.get(f"error_{exc.code}", t["error_generic"]))
    return redirect("assignments:assignment", pk)
