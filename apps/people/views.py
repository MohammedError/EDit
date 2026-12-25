import csv

from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.translation import gettext as _
from django.views.decorators.http import require_POST

from apps.accounts.roles import permission_required_403
from apps.core import audit

from . import importer
from .forms import EmployeeForm, ImportApplyForm, ImportUploadForm, UnitForm
from .models import Branch, Department, Employee, EmployeeGroup, ImportBatch, JobRole

IMPORT_ERROR_MESSAGES = {
    "too_large": lambda p: _("The file is larger than 5 MB."),
    "unsupported_type": lambda p: _("Please upload an Excel (.xlsx) or CSV file."),
    "unreadable": lambda p: _("The file could not be read. Save it again as .xlsx or UTF-8 CSV and retry."),
    "too_many_rows": lambda p: _("The file has more than %(limit)s rows.") % p,
    "missing_columns": lambda p: _("Required columns are missing: %(columns)s. The first row must contain the column titles.") % p,
    "empty": lambda p: _("The file is empty."),
    "already_processed": lambda p: _("This import was already processed."),
}


def filtered_employees(request):
    qs = Employee.objects.select_related("department", "branch").prefetch_related("groups")
    params = request.GET
    q = params.get("q", "").strip()
    if q:
        qs = qs.filter(Q(full_name__icontains=q) | Q(email__icontains=q))
    for field, key in (("department_id", "department"), ("branch_id", "branch"), ("groups__id", "group")):
        value = params.get(key, "")
        if value.isdigit():
            qs = qs.filter(**{field: int(value)})
    if params.get("language") in {"ar", "en"}:
        qs = qs.filter(preferred_language=params["language"])
    if params.get("status") in Employee.EmploymentStatus.values:
        qs = qs.filter(employment_status=params["status"])
    if params.get("email_status") in Employee.EmailStatus.values:
        qs = qs.filter(email_status=params["email_status"])
    if params.get("verified") == "yes":
        qs = qs.filter(email_verified_at__isnull=False)
    elif params.get("verified") == "no":
        qs = qs.filter(email_verified_at__isnull=True)
    return qs.distinct()


@permission_required_403("people.view_employee")
def employee_list(request):
    qs = filtered_employees(request)
    page = Paginator(qs, 25).get_page(request.GET.get("page"))
    query = request.GET.copy()
    query.pop("page", None)
    return render(
        request,
        "people/employee_list.html",
        {
            "page": page,
            "total": qs.count(),
            "filters": request.GET,
            "querystring": query.urlencode(),
            "departments": Department.objects.all(),
            "branches": Branch.objects.all(),
            "groups": EmployeeGroup.objects.all(),
            "employment_statuses": Employee.EmploymentStatus.choices,
            "email_statuses": Employee.EmailStatus.choices,
        },
    )


@permission_required_403("people.add_employee")
def employee_create(request):
    form = EmployeeForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        employee = form.save()
        audit.record("employee.create", request=request, target=employee)
        messages.success(request, _("Employee added."))
        return redirect("people:list")
    return render(request, "people/employee_form.html", {"form": form, "is_new": True})


@permission_required_403("people.change_employee")
def employee_edit(request, pk):
    employee = get_object_or_404(Employee, pk=pk)
    form = EmployeeForm(request.POST or None, instance=employee)
    if request.method == "POST" and form.is_valid():
        changed = list(form.changed_data)
        employee = form.save()
        audit.record("employee.update", request=request, target=employee, details={"fields": changed})
        messages.success(request, _("Changes saved."))
        return redirect("people:list")
    return render(request, "people/employee_form.html", {"form": form, "employee": employee, "is_new": False})


@permission_required_403("people.import_employees")
def import_upload(request):
    form = ImportUploadForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        try:
            batch = importer.create_batch(form.cleaned_data["file"], request.user)
        except importer.ImportFileError as exc:
            form.add_error("file", IMPORT_ERROR_MESSAGES[exc.code](exc.params))
        else:
            audit.record("employee.import.upload", request=request, target=batch, details=batch.summary)
            return redirect("people:import_review", pk=batch.pk)
    return render(request, "people/import_upload.html", {"form": form})


@permission_required_403("people.import_employees")
def import_review(request, pk):
    batch = get_object_or_404(ImportBatch, pk=pk, created_by=request.user)
    form = ImportApplyForm(request.POST or None)
    if request.method == "POST" and batch.status == ImportBatch.Status.PREVIEW:
        if "discard" in request.POST:
            batch.status = ImportBatch.Status.DISCARDED
            batch.rows = []
            batch.save(update_fields=["status", "rows"])
            audit.record("employee.import.discard", request=request, target=batch)
            messages.info(request, _("Import discarded. No employees were changed."))
            return redirect("people:list")
        if form.is_valid():
            try:
                result = importer.apply_batch(batch, update_existing=form.cleaned_data["update_existing"])
            except importer.ImportFileError as exc:
                messages.error(request, IMPORT_ERROR_MESSAGES[exc.code](exc.params))
            else:
                audit.record("employee.import.apply", request=request, target=batch, details=result)
                messages.success(
                    request,
                    _("Import complete: %(created)s added, %(updated)s updated, %(skipped)s skipped.") % result,
                )
                return redirect("people:list")
    show = request.GET.get("show", "attention")
    rows = batch.rows
    if show == "attention":
        rows = [r for r in rows if r["action"] in (importer.INVALID, importer.DUPLICATE) or r["warnings"]]
    elif show in {importer.CREATE, importer.UPDATE, importer.UNCHANGED, importer.INVALID, importer.DUPLICATE}:
        rows = [r for r in rows if r["action"] == show]
    return render(
        request,
        "people/import_review.html",
        {"batch": batch, "form": form, "rows": rows[:500], "row_count": len(rows), "show": show},
    )


def _safe_cell(value):
    """Neutralise spreadsheet formula injection in exported values."""
    value = "" if value is None else str(value)
    return "'" + value if value[:1] in ("=", "+", "-", "@", "\t", "\r") else value


@permission_required_403("people.export_employees")
def employee_export(request):
    qs = filtered_employees(request)
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = f'attachment; filename="employees-{timezone.localdate():%Y%m%d}.csv"'
    response.write("﻿")  # BOM so Excel opens Arabic text correctly
    writer = csv.writer(response)
    writer.writerow([
        "name", "email", "language", "department", "branch", "groups", "status", "account_status", "email_status",
        "email_verified_at",
    ])
    for e in qs:
        writer.writerow(
            [
                _safe_cell(v)
                for v in (
                    e.full_name,
                    e.email,
                    e.preferred_language,
                    e.department.name if e.department else "",
                    e.branch.name if e.branch else "",
                    ";".join(g.name for g in e.groups.all()),
                    e.employment_status,
                    e.account_status,
                    e.email_status,
                    timezone.localtime(e.email_verified_at).strftime("%Y-%m-%d %H:%M") if e.email_verified_at else "",
                )
            ]
        )
    audit.record("employee.export", request=request, details={"count": qs.count(), "filters": request.GET.dict()})
    return response


@permission_required_403("people.view_department")
def organisation(request):
    form = UnitForm()
    return render(
        request,
        "people/organisation.html",
        {
            "form": form,
            "departments": Department.objects.all(),
            "branches": Branch.objects.all(),
            "roles": JobRole.objects.all(),
            "groups": EmployeeGroup.objects.all(),
        },
    )


@require_POST
@permission_required_403("people.add_department", "people.add_branch", "people.add_employeegroup")
def organisation_add(request):
    form = UnitForm(request.POST)
    if form.is_valid():
        model = {"department": Department, "branch": Branch, "role": JobRole, "group": EmployeeGroup}[form.cleaned_data["kind"]]
        unit, created = model.objects.get_or_create(name=form.cleaned_data["name"].strip())
        if created:
            audit.record("organisation.add", request=request, target=unit)
            messages.success(request, _("Added."))
        else:
            messages.info(request, _("That name already exists."))
    else:
        messages.error(request, _("Please enter a name."))
    return redirect("people:organisation")


def portrait(request, pk, size):
    """One prepared portrait, only to someone allowed to see it (apps/people/portraits.visible). Everyone else gets a
    plain 404, the same as for a portrait that does not exist."""
    from django.http import Http404, HttpResponse
    from django.shortcuts import get_object_or_404

    from . import portraits
    from .models import Portrait

    if size not in portraits.SIZES:
        raise Http404
    found = get_object_or_404(Portrait.objects.select_related("employee"), pk=pk)
    data = getattr(found, size)
    if not data or not portraits.visible(found, request.user):
        raise Http404
    response = HttpResponse(bytes(data), content_type="image/webp")
    public = found.visibility == Portrait.Visibility.PUBLIC and found.approved_at
    # Short lives, so that a withdrawn or replaced portrait is gone from every browser within minutes.
    response["Cache-Control"] = "public, max-age=300" if public else "private, max-age=300"
    response["X-Content-Type-Options"] = "nosniff"
    return response
