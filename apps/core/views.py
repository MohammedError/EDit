from datetime import timedelta
from urllib.parse import urlencode

from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db import connection
from django.http import HttpResponseNotAllowed, JsonResponse
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.formats import date_format
from django.utils.http import url_has_allowed_host_and_scheme
from django.utils.translation import activate

from apps.accounts.roles import has_management_access, manage_access_required, permission_required_403

from .models import AuditLog


def home(request):
    if not request.user.is_authenticated:
        return welcome(request)
    if has_management_access(request.user):
        return redirect("studio:index" if settings.CONSOLE_FOCUS else "manage:dashboard")
    if request.user.has_perm("courses.author_course"):
        return redirect("studio:index")
    if not settings.LEGACY_EMPLOYEE_PORTAL:
        return redirect("learn:home")
    from apps.learning.views import employee_home

    return employee_home(request)


def healthz(request):
    with connection.cursor() as cursor:
        cursor.execute("SELECT 1")
    return JsonResponse({"status": "ok"})


def set_language(request):
    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])
    lang = request.POST.get("language")
    supported = {code for code, _ in settings.LANGUAGES}
    next_url = request.POST.get("next") or "/"
    if not url_has_allowed_host_and_scheme(next_url, {request.get_host()}, require_https=request.is_secure()):
        next_url = "/"
    response = redirect(next_url)
    if lang in supported:
        activate(lang)
        response.set_cookie(
            settings.LANGUAGE_COOKIE_NAME,
            lang,
            max_age=settings.LANGUAGE_COOKIE_AGE,
            samesite=settings.LANGUAGE_COOKIE_SAMESITE,
            secure=getattr(settings, "LANGUAGE_COOKIE_SECURE", False),
            httponly=True,
        )
        if request.user.is_authenticated:
            if request.user.preferred_language != lang:
                request.user.preferred_language = lang
                request.user.save(update_fields=["preferred_language"])
            # The employee record decides which language a course opens in, so it follows the switch too.
            from apps.people.models import Employee

            Employee.objects.filter(user=request.user).exclude(preferred_language=lang).update(preferred_language=lang)
    return response


@manage_access_required
def dashboard(request):
    """What needs a decision first, then how the open courses stand. Every line leads to where it is dealt with."""
    from apps.courses import covers, learning
    from apps.courses.models import Enrollment
    from apps.courses.strings import count, strings
    from apps.courses.views import page_language
    from apps.outbox.models import OutboundEmail
    from apps.people.models import Employee

    t, user, today = strings(page_language()), request.user, timezone.localdate()
    people = Employee.objects.filter(employment_status=Employee.EmploymentStatus.ACTIVE)
    attention, courses, facts = [], [], [(t["admin_people"], people.count(), "")]
    if user.has_perm("courses.view_course_results"):
        facts += [(t["admin_learning"], Enrollment.objects.filter(completed_at=None).values("employee").distinct().count(), ""),
                  (t["admin_passed"], Enrollment.objects.exclude(passed_at=None).values("employee").distinct().count(), reverse("course_results:index"))]
        reaches = sorted((learning.Reach(c) for c in learning.assigned_courses()[:24]), key=lambda r: (r.due_on is None, r.due_on or today))
        for opening in reaches:
            course = opening.course
            art = covers.known(course.cover) or covers.default_for(course.pk)
            reached = opening.people
            reach = reached.count()
            mine = course.enrollments.filter(employee__in=reached)
            done, passed = mine.exclude(completed_at=None).count(), mine.exclude(passed_at=None).count()
            courses.append({"course": course, "art": art, "painted": done / reach if reach else 0, "due": opening.due_on,
                            "line": t["admin_course_line"].replace("{done}", str(done)).replace("{reach}", str(reach)), "passed": t["admin_passed_line"].replace("{n}", str(passed))})
        if user.has_perm("courses.manage_course_results"):
            below = Enrollment.objects.exclude(completed_at=None).filter(passed_at=None, course__archived_at=None).select_related("employee", "course", "version").order_by("-completed_at")[:40]
            for enrollment in below:
                if len(attention) >= 12:
                    break
                snap = enrollment.version.snapshot
                if not learning.retryable(snap, enrollment, learning.Standing(snap, enrollment)):
                    attention.append({"title": enrollment.employee.full_name, "detail": enrollment.course.title, "text": t["admin_stuck"], "do": t["admin_stuck_do"],
                                      "url": reverse("course_results:person", args=[enrollment.course_id, enrollment.pk])})
    if user.has_perm("outbox.view_email_log"):
        week = OutboundEmail.objects.filter(created_at__gte=timezone.now() - timedelta(days=7), status__in=["failed", "bounced"]).count()
        if week:
            attention.append({"title": count(t["admin_failed"], week), "do": t["admin_failed_do"], "url": reverse("email_log") + "?status=failed"})
    if user.has_perm("people.view_employee"):
        lost = people.exclude(email_status=Employee.EmailStatus.OK).count()
        if lost:
            attention.append({"title": count(t["admin_unreachable"], lost), "do": t["admin_unreachable_do"], "url": reverse("people:list")})
    return render(request, "manage/dashboard.html", {"t": t, "facts": facts, "attention": attention, "courses": courses})


@permission_required_403("core.view_auditlog")
def audit_log(request):
    entries = AuditLog.objects.select_related("actor")
    action = request.GET.get("action", "").strip()
    if action:
        entries = entries.filter(action__startswith=action)
    page = Paginator(entries, 50).get_page(request.GET.get("page"))
    querystring = urlencode({"action": action}) if action else ""
    return render(request, "manage/audit_log.html", {"page": page, "action": action, "querystring": querystring})


def welcome(request):
    """The first page a visitor sees (docs/academy/experience/decisions.md, D2): what the Academy is, how to join and
    what follows, and what is in the library now. Only public facts: course titles and their paintings, and how many
    people have joined, said only from WELCOME_PEOPLE_MIN up so that a small number never points at anyone. Portraits
    appear only when an employee's portrait is approved for this page (apps/people/portraits.py)."""
    from django.shortcuts import render

    from apps.courses import covers, language
    from apps.courses.learning import colleagues, library
    from apps.courses.strings import count, strings
    from apps.courses.views import page_language
    from apps.people.models import Employee

    code = page_language()
    t = strings(code)
    courses = []
    for course in library().order_by("library_since"):
        latest = course.versions.first()
        snap = language.snapshot_in(latest.snapshot, language.reading_language(latest.snapshot, code))
        lessons = sum(len(m.get("lessons", [])) for m in snap.get("modules", []))
        facts = [count(t["count_lessons"], lessons)]
        if snap["course"].get("minutes"):
            facts.append(count(t["count_minutes"], snap["course"]["minutes"]))
        courses.append({"title": snap["course"]["title"], "art": covers.of(snap["course"]), "facts": facts,
                        "language": snap["course"]["language"]})
    # Current employees whose account is active: not former, disabled or switched-off accounts, nor public sign-ups
    people = colleagues().filter(account_status=Employee.AccountStatus.ACTIVE).count()
    portraits = []
    try:
        from apps.people.portraits import public_portraits

        portraits = public_portraits()
    except ImportError:  # the portrait module is optional; the welcome works without it
        pass
    return render(request, "welcome.html", {
        "courses": courses, "portraits": portraits,
        "people": t["w_people"].replace("{n}", str(people)) if people >= WELCOME_PEOPLE_MIN else "",
        "tiles": list(covers.NAMES)[:max(0, 10 - len(portraits))], "ui_language": code})


WELCOME_PEOPLE_MIN = 10
