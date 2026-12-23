"""For administrators: who took a course and how it went, one more attempt, and correcting or withdrawing a certificate.
Authors don't see this; it needs `view_course_results`, and changing anything needs `manage_course_results`."""

from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Count, Prefetch, Q
from django.http import Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_GET, require_POST

from apps.accounts.roles import permission_required_403

from . import certificates, learning, services
from .models import Attempt, Course, CourseCertificate, Enrollment
from .strings import strings
from .views import page_language

STAGES = {
    "learning": Q(completed_at=None), "passed": ~Q(passed_at=None), "below": ~Q(completed_at=None) & Q(passed_at=None),
}


def _context(**extra):
    return {"t": strings(page_language()), **extra}


@permission_required_403("courses.view_course_results")
@require_GET
def index(request):
    done = Q(enrollments__completed_at__isnull=False)
    courses = Course.objects.filter(versions__isnull=False).annotate(
        started=Count("enrollments", distinct=True), completed=Count("enrollments", filter=done, distinct=True),
        passed=Count("enrollments", filter=Q(enrollments__passed_at__isnull=False), distinct=True)).order_by("-updated_at")
    return render(request, "courses/results/index.html", _context(page=Paginator(courses, 30).get_page(request.GET.get("page"))))


@permission_required_403("courses.view_course_results")
@require_GET
def course(request, course_id):
    found = get_object_or_404(Course, pk=course_id)
    valid = Prefetch("certificates", CourseCertificate.objects.filter(status=CourseCertificate.Status.VALID), to_attr="valid")
    rows = found.enrollments.select_related("employee__department", "version").defer("version__snapshot").prefetch_related(valid)
    stage, query = request.GET.get("stage", ""), " ".join(request.GET.get("q", "").split())[:100]
    if stage in STAGES:
        rows = rows.filter(STAGES[stage])
    else:
        stage = ""
    if query:
        rows = rows.filter(Q(employee__full_name__icontains=query) | Q(employee__email__icontains=query))
    page = Paginator(rows.order_by("employee__full_name"), 50).get_page(request.GET.get("page"))
    t = strings(page_language())
    stages = [{"value": key, "label": t[f"results_{key or 'all'}"], "current": key == stage} for key in ("", *STAGES)]
    return render(request, "courses/results/course.html", _context(course=found, page=page, stages=stages, stage=stage, query=query, hard=_hardest(found, t)))


ENOUGH_PEOPLE = 5  # fewer answers say more about the people than about the question


def _hardest(found, t):
    """Questions of the newest version that most people miss at the first attempt, for whoever improves the lesson."""
    version = found.versions.first()
    if version is None:
        return []
    asked = {(b["id"], learning.block_print(b)): (b, lesson) for lesson in learning.lessons_of(version.snapshot) for b in lesson["blocks"] if b["kind"] == "question"}
    first = {}
    rows = Attempt.objects.filter(enrollment__course=found, block_id__in={k[0] for k in asked}).order_by("number").values_list("block_id", "content", "enrollment_id", "passed")
    for block, content, person, passed in rows:
        first.setdefault((str(block), content), {}).setdefault(person, passed)
    out = [{"prompt": asked[k][0]["data"]["prompt"], "lesson": asked[k][1]["title"], "right": sum(v.values()), "total": len(v)}
           for k, v in first.items() if k in asked and len(v) >= ENOUGH_PEOPLE and not all(v.values())]
    out.sort(key=lambda x: x["right"] / x["total"])
    return [{**x, "line": t["hard_line"].replace("{n}", str(x["right"])).replace("{total}", str(x["total"])), "share": x["right"] / x["total"]} for x in out[:5]]


def _enrollment(course_id, pk):
    return get_object_or_404(Enrollment.objects.select_related("employee__department", "version", "course"), pk=pk, course_id=course_id)


@permission_required_403("courses.view_course_results")
@require_GET
def person(request, course_id, pk):
    enrollment = _enrollment(course_id, pk)
    snap, t = enrollment.version.snapshot, strings(page_language())
    standing = learning.Standing(snap, enrollment)
    tries = {}
    for attempt in enrollment.attempts.all():
        tries.setdefault(str(attempt.block_id), []).append(attempt)
    questions = []
    for lesson in learning.lessons_of(snap):
        for block in lesson["blocks"]:
            if block["kind"] == "question":
                record, made = standing.records.get(block["id"]), tries.get(block["id"], [])
                questions.append({
                    "id": block["id"], "lesson": lesson["title"], "prompt": block["data"]["prompt"], "tries": len(made),
                    "state": t["result_right"] if record and record.passed_at else t["result_wrong"] if made else t["result_none"],
                    "passed": bool(record and record.passed_at),
                    "stuck": bool(made) and not (record and record.passed_at) and learning.attempts_left(enrollment, block) == 0,
                })
    return render(request, "courses/results/person.html", _context(
        enrollment=enrollment, standing=standing, questions=questions, certificates=enrollment.certificates.select_related("replaced_by"),
        may_change=request.user.has_perm("courses.manage_course_results")))


@permission_required_403("courses.manage_course_results")
@require_POST
def grant(request, course_id, pk):
    try:
        learning.grant_attempt(request.user, _enrollment(course_id, pk), request.POST.get("question"), request)
    except services.CourseError as exc:
        raise Http404 from exc
    messages.success(request, strings(page_language())["result_granted"])
    return redirect("course_results:person", course_id, pk)


@permission_required_403("courses.manage_course_results")
@require_POST
def change_certificate(request, course_id, pk, number):
    enrollment, t = _enrollment(course_id, pk), strings(page_language())
    certificate = get_object_or_404(enrollment.certificates, public_id=number)
    reason = request.POST.get("reason", "")
    try:
        if request.POST.get("action") == "reissue":
            new = certificates.reissue(certificate, actor=request.user, reason=reason, holder_name=request.POST.get("name"), request=request)
            learning.send_certificate(new)
            messages.success(request, t["certificate_reissued"])
        else:
            certificates.revoke(certificate, actor=request.user, reason=reason, request=request)
            messages.success(request, t["certificate_withdrawn"])
    except services.CourseError as exc:
        messages.error(request, t[f"error_{exc.code}"])
    return redirect("course_results:person", course_id, pk)


@permission_required_403("courses.view_course_results")
@require_GET
def certificate_pdf(request, course_id, pk, number):
    certificate = get_object_or_404(_enrollment(course_id, pk).certificates, public_id=number)
    return pdf_response(certificate, request.GET.get("lang"), request.GET.get("paper"))


def pdf_response(certificate, language=None, paper=None):
    response = HttpResponse(certificates.render(certificate, language, paper or "a4"), content_type="application/pdf")
    response["Content-Disposition"] = f'attachment; filename="certificate-{certificate.public_id}.pdf"'
    response["Cache-Control"] = "private, no-store"
    return response
