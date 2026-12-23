from django import forms
from django.contrib import messages
from django.http import Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.translation import gettext as _
from django.utils.translation import gettext_lazy
from django.views.decorators.http import require_POST

from apps.accounts.roles import permission_required_403
from apps.core import audit
from apps.people.models import Branch, Department, Employee

from . import quiz, reports
from .models import AttemptAllowance, LessonProgress, Program, QuizAttempt


class ProgramSettingsForm(forms.ModelForm):
    class Meta:
        model = Program
        fields = ["pass_mark", "max_attempts", "is_published"]
        labels = {"is_published": gettext_lazy("Published (visible to employees)")}


class AllowanceForm(forms.Form):
    extra = forms.IntegerField(label=gettext_lazy("Extra attempts"), min_value=1, max_value=5, initial=1)
    note = forms.CharField(label=gettext_lazy("Note (why)"), max_length=300)


@permission_required_403("learning.view_program")
def programs(request):
    items = []
    for program in Program.objects.all():
        _rows, summary = reports.build(program)
        items.append({
            "program": program, "summary": summary,
            "lessons": program.lessons().count(),
            "questions": program.questions.filter(is_active=True).count(),
        })
    return render(request, "learning/manage/programs.html", {"items": items})


@permission_required_403("learning.publish_program")
def program_settings(request, slug):
    program = get_object_or_404(Program, slug=slug)
    form = ProgramSettingsForm(request.POST or None, instance=program)
    if request.method == "POST" and form.is_valid():
        changed = {name: form.cleaned_data[name] for name in form.changed_data}
        form.save()
        if changed:
            audit.record("program.settings", request=request, target=program, details=changed)
        messages.success(request, _("Program settings saved."))
        return redirect("learning_manage:programs")
    return render(request, "learning/manage/program_settings.html", {"program": program, "form": form})


def _filters(request):
    department = Department.objects.filter(pk=request.GET.get("department") or None).first()
    branch = Branch.objects.filter(pk=request.GET.get("branch") or None).first()
    return department, branch


@permission_required_403("learning.view_reports")
def report(request, slug):
    program = get_object_or_404(Program, slug=slug)
    department, branch = _filters(request)
    rows, summary = reports.build(program, department=department, branch=branch)
    stage = request.GET.get("stage", "")
    shown = [r for r in rows if r.stage == stage] if stage else rows
    return render(request, "learning/manage/report.html", {
        "program": program, "summary": summary, "rows": shown[:500], "truncated": len(shown) > 500,
        "by_department": reports.breakdown(rows, "department"), "by_branch": reports.breakdown(rows, "branch"),
        "departments": Department.objects.all(), "branches": Branch.objects.all(),
        "department": department, "branch": branch, "stage": stage,
        "stages": [
            ("not_started", _("Not signed in yet")), ("signed_in", _("Signed in, no lessons")),
            ("learning", _("Learning")), ("quiz", _("Took the quiz, not certified")), ("certified", _("Certified")),
        ],
    })


@permission_required_403("learning.view_reports", "learning.export_reports")
def report_export(request, slug, fmt):
    if fmt not in ("csv", "xlsx"):
        raise Http404
    program = get_object_or_404(Program, slug=slug)
    department, branch = _filters(request)
    rows, summary = reports.build(program, department=department, branch=branch)
    stamp = f"{program.slug}-{timezone.localdate():%Y%m%d}"
    if fmt == "xlsx":
        body = reports.to_xlsx(rows, summary, program)
        response = HttpResponse(body, content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
        response["Content-Disposition"] = f'attachment; filename="report-{stamp}.xlsx"'
    else:
        response = HttpResponse(reports.to_csv(rows, summary), content_type="text/csv; charset=utf-8")
        response["Content-Disposition"] = f'attachment; filename="report-{stamp}.csv"'
    response["Cache-Control"] = "private, no-store"
    audit.record("report.export", request=request, target=program, details={
        "format": fmt, "rows": len(rows),
        "department": department.name if department else "", "branch": branch.name if branch else "",
    })
    return response


@permission_required_403("learning.view_reports", "people.view_employee")
def learner(request, slug, employee_pk):
    program = get_object_or_404(Program, slug=slug)
    employee = get_object_or_404(Employee.objects.select_related("user", "department", "branch"), pk=employee_pk)
    user = employee.user
    lessons = list(program.lessons().select_related("module"))
    progress = {}
    attempts, st, certificates = [], None, []
    if user:
        progress = {p.lesson_id: p for p in LessonProgress.objects.filter(user=user, lesson__in=lessons)}
        attempts = QuizAttempt.objects.filter(user=user, program=program).order_by("number")
        st = quiz.status(user, program)
        certificates = user.certificates.filter(program=program)
    return render(request, "learning/manage/learner.html", {
        "program": program, "employee": employee, "lessons": [(lesson, progress.get(lesson.pk)) for lesson in lessons],
        "attempts": attempts, "st": st, "certificates": certificates, "form": AllowanceForm(),
    })


@require_POST
@permission_required_403("learning.grant_attempts")
def grant_attempts(request, slug, employee_pk):
    program = get_object_or_404(Program, slug=slug)
    employee = get_object_or_404(Employee, pk=employee_pk)
    form = AllowanceForm(request.POST)
    if employee.user is None:
        messages.error(request, _("This employee hasn't signed in yet."))
    elif not form.is_valid():
        messages.error(request, _("Please enter the number of attempts and a note."))
    else:
        allowance = AttemptAllowance.objects.create(
            user=employee.user, program=program, extra=form.cleaned_data["extra"],
            note=form.cleaned_data["note"], granted_by=request.user,
        )
        audit.record("quiz.attempts_granted", request=request, target=employee, details={
            "program": program.slug, "extra": allowance.extra, "note": allowance.note,
        })
        messages.success(request, _("Extra attempts granted."))
    return redirect("learning_manage:learner", slug=program.slug, employee_pk=employee.pk)
