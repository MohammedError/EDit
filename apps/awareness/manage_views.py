"""Administration: awareness results, participant detail and certificates."""

import csv
from collections import defaultdict

from django import forms
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.translation import gettext as _
from django.utils.translation import gettext_lazy
from django.views.decorators.http import require_POST

from apps.accounts.roles import permission_required_403
from apps.core import audit
from apps.people.models import Branch, Department, Employee

from . import content, services
from .certificate_pdf import render_certificate
from .models import AwarenessCertificate, Participation, public_id_candidates
from .validators import InvalidInput, clean_name

STAGES = [
    ("not_started", gettext_lazy("Not started")),
    ("scenes", gettext_lazy("Watching the scenes")),
    ("questions", gettext_lazy("Answering the questions")),
    ("passed", gettext_lazy("Completed")),
]


def _safe_cell(value):
    value = "" if value is None else str(value)
    return "'" + value if value[:1] in ("=", "+", "-", "@", "\t", "\r") else value


class Row:
    __slots__ = ("employee", "participation", "stage", "certificate")

    def __init__(self, employee, participation, certificate):
        self.employee = employee
        self.participation = participation
        self.certificate = certificate
        if participation is None:
            self.stage = "not_started"
        elif participation.status == Participation.Status.PASSED:
            self.stage = "passed"
        elif services.scenes_done(participation):
            self.stage = "questions"
        else:
            self.stage = "scenes"

    @property
    def mismatch(self):
        return self.participation is not None and self.participation.name_mismatch


def _rows(request, experience):
    employees = Employee.objects.filter(employment_status=Employee.EmploymentStatus.ACTIVE).select_related(
        "department", "branch"
    )
    params = request.GET
    q = params.get("q", "").strip()
    if q:
        employees = employees.filter(Q(full_name__icontains=q) | Q(email__icontains=q))
    for field, key in (("department_id", "department"), ("branch_id", "branch")):
        if params.get(key, "").isdigit():
            employees = employees.filter(**{field: int(params[key])})
    participations = {
        p.employee_id: p
        for p in Participation.objects.filter(experience=experience, employee__in=employees).select_related("employee")
    }
    certificates = {
        c.participation_id: c
        for c in AwarenessCertificate.objects.filter(
            participation__experience=experience, status=AwarenessCertificate.Status.VALID
        )
    }
    rows = []
    for employee in employees:
        participation = participations.get(employee.pk)
        cert = certificates.get(participation.pk) if participation else None
        rows.append(Row(employee, participation, cert))
    return rows


def _filtered(request, rows):
    stage = request.GET.get("stage", "")
    if stage in dict(STAGES):
        rows = [r for r in rows if r.stage == stage]
    if request.GET.get("mismatch") == "1":
        rows = [r for r in rows if r.mismatch]
    return rows


def _summary(rows):
    population = len(rows)
    passed = [r for r in rows if r.stage == "passed"]
    started = [r for r in rows if r.stage != "not_started"]
    attempts = [r.participation.attempts_count for r in passed if r.participation.attempts_count]
    return {
        "population": population,
        "started": len(started),
        "passed": len(passed),
        "passed_pct": round(100 * len(passed) / population) if population else 0,
        "started_pct": round(100 * len(started) / population) if population else 0,
        "first_try": sum(1 for a in attempts if a == 1),
        "mismatches": sum(1 for r in rows if r.mismatch),
    }


def _breakdown(rows, attribute):
    groups = defaultdict(lambda: {"total": 0, "passed": 0})
    for r in rows:
        unit = getattr(r.employee, attribute)
        name = unit.name if unit else "—"
        groups[name]["total"] += 1
        groups[name]["passed"] += r.stage == "passed"
    return [
        {"name": name, **g, "pct": round(100 * g["passed"] / g["total"]) if g["total"] else 0}
        for name, g in sorted(groups.items())
    ]


@permission_required_403("awareness.view_results")
def results(request):
    experience = services.current_experience()
    all_rows = _rows(request, experience)
    rows = _filtered(request, all_rows)
    page = Paginator(rows, 50).get_page(request.GET.get("page"))
    query = request.GET.copy()
    query.pop("page", None)
    return render(request, "awareness/manage/results.html", {
        "experience": experience, "summary": _summary(all_rows), "page": page, "shown": len(rows),
        "by_department": _breakdown(all_rows, "department"), "by_branch": _breakdown(all_rows, "branch"),
        "departments": Department.objects.all(), "branches": Branch.objects.all(), "stages": STAGES,
        "filters": request.GET, "querystring": query.urlencode(), "data": content.load(),
    })


@permission_required_403("awareness.view_results", "awareness.export_results")
def results_export(request):
    experience = services.current_experience()
    rows = _filtered(request, _rows(request, experience))
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = f'attachment; filename="awareness-results-{timezone.localdate():%Y%m%d}.csv"'
    response["Cache-Control"] = "private, no-store"
    response.write("\ufeff")  # BOM so Excel opens Arabic text correctly
    writer = csv.writer(response)
    writer.writerow([
        "roster_name", "name_on_certificate", "name_differs", "email", "department", "branch", "language", "stage",
        "scenes_seen", "attempts", "best_correct", "completed_at", "certificate_id",
    ])
    for r in rows:
        p = r.participation
        writer.writerow([_safe_cell(v) for v in (
            r.employee.full_name, p.display_name if p else "", "yes" if r.mismatch else "", r.employee.email,
            r.employee.department.name if r.employee.department else "",
            r.employee.branch.name if r.employee.branch else "",
            p.language if p else r.employee.preferred_language, r.stage,
            len(p.scenes_seen) if p else 0, p.attempts_count if p else 0,
            p.best_correct if p and p.best_correct is not None else "",
            timezone.localtime(p.completed_at).strftime("%Y-%m-%d %H:%M") if p and p.completed_at else "",
            r.certificate.public_id if r.certificate else "",
        )])
    audit.record("awareness.results_exported", request=request, details={"rows": len(rows), "filters": request.GET.dict()})
    return response


class ReasonForm(forms.Form):
    reason = forms.CharField(label=gettext_lazy("Reason"), max_length=300, widget=forms.Textarea(attrs={"rows": 2}))


class ReissueForm(ReasonForm):
    holder_name = forms.CharField(label=gettext_lazy("Name on the new certificate"), max_length=80)

    def clean_holder_name(self):
        try:
            return clean_name(self.cleaned_data["holder_name"])
        except InvalidInput:
            raise forms.ValidationError(_("Use letters only — no numbers or symbols.")) from None


def _question_rows(attempt, lang):
    rows = []
    for key in content.question_keys():
        item = content.question(key)
        stored = attempt.answers.get(key)
        rows.append({
            "prompt": content.fill(item[lang]["prompt"], lang),
            "chosen": content.fill(item[lang]["options"].get(stored["option"], "—"), lang) if stored else "—",
            "correct": stored["correct"] if stored else None,
        })
    return rows


@permission_required_403("awareness.view_results", "people.view_employee")
def participant(request, pk):
    participation = get_object_or_404(
        Participation.objects.select_related("employee__department", "employee__branch", "experience"), pk=pk
    )
    lang = "en" if (request.LANGUAGE_CODE or "ar").startswith("en") else "ar"
    attempts = [
        {"attempt": a, "questions": _question_rows(a, lang)} for a in participation.attempts.order_by("number")
    ]
    certificates = participation.certificates.select_related("revoked_by", "replaced_by").prefetch_related("events__actor")
    data = content.load()
    scenes = [
        {"title": s[lang]["title"], "seen": s["key"] in participation.scenes_seen} for s in data["scenes"]
    ]
    return render(request, "awareness/manage/participant.html", {
        "p": participation, "employee": participation.employee, "attempts": attempts, "scenes": scenes,
        "certificates": certificates, "reason_form": ReasonForm(),
        "reissue_form": ReissueForm(initial={"holder_name": participation.employee.full_name or participation.display_name}),
    })


@permission_required_403("awareness.view_awarenesscertificate")
def certificates(request):
    qs = AwarenessCertificate.objects.select_related("participation__employee")
    q = request.GET.get("q", "").strip()
    status = request.GET.get("status", "")
    if q:
        qs = qs.filter(
            Q(holder_name__icontains=q) | Q(participation__employee__email__icontains=q)
            | Q(public_id__in=public_id_candidates(q) or [q])
        )
    if status in AwarenessCertificate.Status.values:
        qs = qs.filter(status=status)
    page = Paginator(qs, 25).get_page(request.GET.get("page"))
    return render(request, "awareness/manage/certificates.html", {
        "page": page, "q": q, "status": status, "statuses": AwarenessCertificate.Status.choices,
        "counts": {
            "valid": AwarenessCertificate.objects.filter(status=AwarenessCertificate.Status.VALID).count(),
            "revoked": AwarenessCertificate.objects.filter(status=AwarenessCertificate.Status.REVOKED).count(),
        },
    })


@permission_required_403("awareness.view_awarenesscertificate")
def certificate_pdf(request, public_id):
    cert = get_object_or_404(AwarenessCertificate, public_id=public_id)
    lang = request.GET.get("lang") if request.GET.get("lang") in ("ar", "en") else cert.language
    response = HttpResponse(render_certificate(cert, lang), content_type="application/pdf")
    response["Content-Disposition"] = f'inline; filename="certificate-{cert.public_id}-{lang}.pdf"'
    response["Cache-Control"] = "private, no-store"
    return response


@require_POST
@permission_required_403("awareness.revoke_awarenesscertificate")
def certificate_revoke(request, public_id):
    cert = get_object_or_404(AwarenessCertificate, public_id=public_id)
    form = ReasonForm(request.POST)
    if not form.is_valid():
        messages.error(request, _("Please give a reason."))
    elif not cert.is_valid:
        messages.info(request, _("This certificate is already revoked."))
    else:
        services.revoke_certificate(cert, actor=request.user, reason=form.cleaned_data["reason"], request=request)
        messages.success(request, _("Certificate revoked. The verification page now shows it as revoked."))
    return redirect("awareness_manage:participant", pk=cert.participation_id)


@require_POST
@permission_required_403("awareness.reissue_awarenesscertificate", "awareness.revoke_awarenesscertificate")
def certificate_reissue(request, public_id):
    cert = get_object_or_404(AwarenessCertificate, public_id=public_id)
    form = ReissueForm(request.POST)
    if not form.is_valid():
        for errors in form.errors.values():
            messages.error(request, errors[0])
    elif not cert.is_valid:
        messages.info(request, _("Only a valid certificate can be reissued."))
    else:
        new = services.reissue_certificate(
            cert, actor=request.user, reason=form.cleaned_data["reason"],
            holder_name=form.cleaned_data["holder_name"], request=request,
        )
        messages.success(request, _("New certificate %(id)s issued. The previous one is revoked and points to it.")
                         % {"id": new.public_id})
    return redirect("awareness_manage:participant", pk=cert.participation_id)
