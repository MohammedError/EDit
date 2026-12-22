"""Roster import: parse CSV/XLSX, validate, detect duplicates, and apply after human review."""

import csv
import io
import zipfile

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db import transaction
from django.utils import timezone

from .models import Branch, Department, Employee, EmployeeGroup, ImportBatch, JobRole

# Accepted header spellings (lower-cased, stripped) -> canonical field.
HEADER_ALIASES = {
    "full_name": {"name", "full name", "full_name", "employee name", "الاسم", "الاسم الكامل", "اسم الموظف"},
    "email": {"email", "e-mail", "work email", "email address", "البريد", "البريد الإلكتروني", "البريد الالكتروني", "الايميل", "الإيميل"},
    "language": {"language", "preferred language", "lang", "اللغة", "اللغة المفضلة"},
    "department": {"department", "dept", "الإدارة", "الادارة", "القسم"},
    "branch": {"branch", "location", "الفرع"},
    "groups": {"group", "groups", "المجموعة", "المجموعات"},
    "status": {"status", "employee status", "الحالة", "حالة الموظف"},
    "job_role": {"job role", "role", "job title", "title", "position", "الدور", "الدور الوظيفي", "المسمى", "المسمى الوظيفي", "الوظيفة"},
    "hired_on": {"start date", "hire date", "hired on", "joined", "تاريخ الانضمام", "تاريخ التعيين", "تاريخ المباشرة"},
}
LANGUAGE_VALUES = {
    "ar": {"ar", "arabic", "عربي", "عربية", "العربية"},
    "en": {"en", "english", "eng", "انجليزي", "إنجليزي", "الانجليزية", "الإنجليزية", "انجليزية", "إنجليزية"},
}
STATUS_VALUES = {
    "active": {"active", "نشط", "فعال", "على رأس العمل"},
    "inactive": {"inactive", "غير نشط", "موقوف", "غير فعال"},
}

# Row actions
CREATE, UPDATE, UNCHANGED, INVALID, DUPLICATE = "create", "update", "unchanged", "invalid", "duplicate"


class ImportFileError(Exception):
    """The file as a whole cannot be imported. `code` maps to a translated message in the view."""

    def __init__(self, code, **params):
        super().__init__(code)
        self.code = code
        self.params = params


def _clean(value):
    if value is None:
        return ""
    if isinstance(value, float) and value.is_integer():
        value = int(value)
    return " ".join(str(value).split())


def _lookup(value, table):
    key = value.strip().lower()
    for canonical, spellings in table.items():
        if key in spellings:
            return canonical
    return None


def read_table(uploaded_file):
    """Return a list of rows (lists of cell strings), header first."""
    name = (uploaded_file.name or "").lower()
    if uploaded_file.size > settings.IMPORT_MAX_FILE_BYTES:
        raise ImportFileError("too_large")
    data = uploaded_file.read()
    if name.endswith(".xlsx"):
        return _read_xlsx(data)
    if name.endswith(".csv"):
        return _read_csv(data)
    raise ImportFileError("unsupported_type")


def _read_xlsx(data):
    from openpyxl import load_workbook

    if not zipfile.is_zipfile(io.BytesIO(data)):
        raise ImportFileError("unreadable")
    try:
        workbook = load_workbook(io.BytesIO(data), read_only=True, data_only=True)
    except Exception as exc:  # openpyxl raises many types for corrupt files
        raise ImportFileError("unreadable") from exc
    sheet = workbook.worksheets[0]
    rows = []
    for row in sheet.iter_rows(values_only=True):
        rows.append([_clean(cell) for cell in row])
        if len(rows) > settings.IMPORT_MAX_ROWS + 1:
            raise ImportFileError("too_many_rows", limit=settings.IMPORT_MAX_ROWS)
    workbook.close()
    return rows


def _read_csv(data):
    for encoding in ("utf-8-sig", "cp1256"):
        try:
            text = data.decode(encoding)
            break
        except UnicodeDecodeError:
            continue
    else:
        raise ImportFileError("unreadable")
    try:
        dialect = csv.Sniffer().sniff(text[:4096], delimiters=",;\t")
    except csv.Error:
        dialect = csv.excel
    rows = [[_clean(cell) for cell in row] for row in csv.reader(io.StringIO(text), dialect)]
    if len(rows) > settings.IMPORT_MAX_ROWS + 1:
        raise ImportFileError("too_many_rows", limit=settings.IMPORT_MAX_ROWS)
    return rows


def map_headers(header_row):
    mapping = {}
    for index, raw in enumerate(header_row):
        key = raw.strip().lower()
        for field, aliases in HEADER_ALIASES.items():
            if key in aliases and field not in mapping:
                mapping[field] = index
    missing = [field for field in ("full_name", "email") if field not in mapping]
    if missing:
        raise ImportFileError("missing_columns", columns=", ".join(missing))
    return mapping


def _date(value):
    """A start date as written in a sheet: ISO (2026-03-01), day/month/year, or an Excel date. Unreadable: empty."""
    import datetime

    if isinstance(value, (datetime.date, datetime.datetime)):
        return (value.date() if isinstance(value, datetime.datetime) else value).isoformat()
    text = str(value or "").strip().split(" ")[0]
    for pattern in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%Y/%m/%d"):
        try:
            return datetime.datetime.strptime(text, pattern).date().isoformat()
        except ValueError:
            continue
    return ""


def validate_rows(table):
    """Validate every row and decide its action. Pure function apart from reading existing employees."""
    rows = [row for row in table if any(cell for cell in row)]
    if not rows:
        raise ImportFileError("empty")
    mapping = map_headers(rows[0])

    def cell(row, field):
        index = mapping.get(field)
        return row[index] if index is not None and index < len(row) else ""

    existing = {e.email: e for e in Employee.objects.select_related("department", "branch").prefetch_related("groups")}
    seen = {}
    results = []
    for offset, row in enumerate(rows[1:], start=2):
        email = cell(row, "email").strip().lower()
        raw_language = cell(row, "language")
        raw_status = cell(row, "status")
        entry = {
            "row": offset,
            "full_name": cell(row, "full_name"),
            "email": email,
            "language": _lookup(raw_language, LANGUAGE_VALUES) if raw_language else "ar",
            "department": cell(row, "department"),
            "branch": cell(row, "branch"),
            "groups": [g.strip() for g in cell(row, "groups").replace("؛", ";").split(";") if g.strip()],
            "status": _lookup(raw_status, STATUS_VALUES) if raw_status else "active",
            # Optional columns: absent means "leave what is recorded as it is", never "clear it".
            "job_role": cell(row, "job_role").strip()[:150] if "job_role" in mapping else None,
            "hired_on": _date(cell(row, "hired_on")) if "hired_on" in mapping else None,
            "errors": [],
            "warnings": [],
            "action": None,
        }
        if not raw_language:
            entry["warnings"].append("language_defaulted")
        if not entry["full_name"]:
            entry["errors"].append("name_missing")
        elif len(entry["full_name"]) > 200:
            entry["errors"].append("name_too_long")
        if not email:
            entry["errors"].append("email_missing")
        else:
            try:
                validate_email(email)
            except ValidationError:
                entry["errors"].append("email_invalid")
        if entry["language"] is None:
            entry["errors"].append("language_invalid")
        if entry["status"] is None:
            entry["errors"].append("status_invalid")

        if entry["errors"]:
            entry["action"] = INVALID
        elif email in seen:
            entry["action"] = DUPLICATE
            entry["duplicate_of_row"] = seen[email]
        else:
            seen[email] = offset
            current = existing.get(email)
            if current is None:
                entry["action"] = CREATE
            else:
                entry["employee_id"] = current.pk
                entry["action"] = UNCHANGED if _same(current, entry) else UPDATE
        results.append(entry)

    summary = {action: 0 for action in (CREATE, UPDATE, UNCHANGED, INVALID, DUPLICATE)}
    for entry in results:
        summary[entry["action"]] += 1
    summary["total"] = len(results)
    return results, summary


def _same(employee, entry):
    return (
        employee.full_name == entry["full_name"]
        and employee.preferred_language == entry["language"]
        and (employee.department.name if employee.department else "") == entry["department"]
        and (employee.branch.name if employee.branch else "") == entry["branch"]
        and employee.employment_status == entry["status"]
        and sorted(g.name for g in employee.groups.all()) == sorted(entry["groups"])
        and (entry.get("job_role") is None or (employee.job_role.name if employee.job_role else "") == entry["job_role"])
        and (entry.get("hired_on") is None or (employee.hired_on.isoformat() if employee.hired_on else "") == entry["hired_on"])
    )


def create_batch(uploaded_file, user):
    table = read_table(uploaded_file)
    rows, summary = validate_rows(table)
    return ImportBatch.objects.create(
        created_by=user, original_filename=uploaded_file.name[:255], rows=rows, summary=summary
    )


@transaction.atomic
def apply_batch(batch, *, update_existing=True):
    """Apply a reviewed batch. Re-checks existence by email so concurrent edits cannot create duplicates."""
    batch = ImportBatch.objects.select_for_update().get(pk=batch.pk)
    if batch.status != ImportBatch.Status.PREVIEW:
        raise ImportFileError("already_processed")

    cache = {Department: {}, Branch: {}, EmployeeGroup: {}, JobRole: {}}

    def unit(model, name):
        if not name:
            return None
        if name not in cache[model]:
            cache[model][name], _ = model.objects.get_or_create(name=name[:150])
        return cache[model][name]

    created = updated = skipped = 0
    for entry in batch.rows:
        if entry["action"] not in (CREATE, UPDATE):
            skipped += 1
            continue
        employee = Employee.objects.filter(email__iexact=entry["email"]).first()
        if employee is not None and not update_existing:
            skipped += 1
            continue
        if employee is None:
            employee = Employee(email=entry["email"])
            created += 1
        else:
            updated += 1
        employee.full_name = entry["full_name"]
        employee.preferred_language = entry["language"]
        employee.department = unit(Department, entry["department"])
        employee.branch = unit(Branch, entry["branch"])
        employee.employment_status = entry["status"]
        if entry.get("job_role") is not None:
            employee.job_role = unit(JobRole, entry["job_role"])
        if entry.get("hired_on") is not None:
            employee.hired_on = entry["hired_on"] or None
        employee.save()
        employee.groups.set([unit(EmployeeGroup, name) for name in entry["groups"]])

    batch.status = ImportBatch.Status.APPLIED
    batch.applied_at = timezone.now()
    batch.summary = {**batch.summary, "result": {"created": created, "updated": updated, "skipped": skipped}}
    batch.save(update_fields=["status", "applied_at", "summary"])
    return batch.summary["result"]
