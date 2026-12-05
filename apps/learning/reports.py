"""Program completion reporting for administrators. Counts real activity only (no "opened email" metrics)."""

import csv
import io
from dataclasses import dataclass, field

from django.db.models import Count, Max, Q
from django.utils import timezone

from apps.people.models import Employee

from .models import LessonProgress, QuizAttempt


def safe_cell(value):
    """Neutralise spreadsheet formula injection in exported values."""
    value = "" if value is None else str(value)
    return "'" + value if value[:1] in ("=", "+", "-", "@", "\t", "\r") else value


@dataclass
class Row:
    employee: Employee
    lessons_done: int
    attempts: int
    best_score: int | None
    passed: bool
    certificate_code: str
    certified_on: object

    @property
    def stage(self):
        if self.certificate_code:
            return "certified"
        if self.attempts:
            return "quiz"
        if self.lessons_done:
            return "learning"
        if self.employee.user_id:
            return "signed_in"
        return "not_started"


@dataclass
class Summary:
    population: int = 0
    signed_in: int = 0
    started: int = 0
    lessons_complete: int = 0
    certified: int = 0
    total_lessons: int = 0

    def pct(self, value):
        return round(100 * value / self.population) if self.population else 0

    @property
    def certified_pct(self):
        return self.pct(self.certified)

    @property
    def started_pct(self):
        return self.pct(self.started)


@dataclass
class Breakdown:
    label: str
    population: int = 0
    started: int = 0
    certified: int = 0
    rows: list = field(default_factory=list, repr=False)

    @property
    def certified_pct(self):
        return round(100 * self.certified / self.population) if self.population else 0


def build(program, *, department=None, branch=None, include_inactive=False):
    from apps.certificates.models import Certificate

    employees = Employee.objects.select_related("department", "branch", "user")
    if not include_inactive:
        employees = employees.filter(employment_status=Employee.EmploymentStatus.ACTIVE)
    if department:
        employees = employees.filter(department=department)
    if branch:
        employees = employees.filter(branch=branch)
    employees = list(employees.order_by("full_name"))
    user_ids = [e.user_id for e in employees if e.user_id]
    total_lessons = program.lessons().count()

    done = dict(
        LessonProgress.objects.filter(user_id__in=user_ids, lesson__module__program=program, completed_at__isnull=False)
        .values("user_id").annotate(n=Count("id")).values_list("user_id", "n")
    )
    attempts = {
        r["user_id"]: r
        for r in QuizAttempt.objects.filter(user_id__in=user_ids, program=program)
        .values("user_id").annotate(n=Count("id"), best=Max("score"), passed=Count("id", filter=Q(passed=True)))
    }
    certs = {
        c.user_id: c
        for c in Certificate.objects.filter(user_id__in=user_ids, program=program, status=Certificate.Status.VALID)
    }

    rows, summary = [], Summary(population=len(employees), total_lessons=total_lessons)
    for e in employees:
        a = attempts.get(e.user_id, {})
        cert = certs.get(e.user_id)
        row = Row(
            employee=e, lessons_done=done.get(e.user_id, 0) if e.user_id else 0,
            attempts=a.get("n", 0), best_score=a.get("best"), passed=bool(a.get("passed")),
            certificate_code=cert.code if cert else "", certified_on=cert.completed_at if cert else None,
        )
        rows.append(row)
        summary.signed_in += bool(e.user_id)
        summary.started += row.lessons_done > 0
        summary.lessons_complete += total_lessons > 0 and row.lessons_done >= total_lessons
        summary.certified += bool(cert)
    return rows, summary


def breakdown(rows, key):
    groups = {}
    for row in rows:
        unit = getattr(row.employee, key)
        label = unit.name if unit else "—"
        b = groups.setdefault(label, Breakdown(label))
        b.population += 1
        b.started += row.lessons_done > 0
        b.certified += bool(row.certificate_code)
    return sorted(groups.values(), key=lambda b: (-b.certified_pct, b.label))


HEADERS = [
    "name", "email", "department", "branch", "employee_status", "signed_in",
    "lessons_done", "lessons_total", "quiz_attempts", "best_score", "passed", "certificate_id", "certified_on",
]


def _values(row, total_lessons):
    e = row.employee
    return [
        e.full_name, e.email, e.department.name if e.department else "", e.branch.name if e.branch else "",
        e.employment_status, "yes" if e.user_id else "no", row.lessons_done, total_lessons, row.attempts,
        "" if row.best_score is None else row.best_score, "yes" if row.passed else "no", row.certificate_code,
        timezone.localtime(row.certified_on).strftime("%Y-%m-%d") if row.certified_on else "",
    ]


def to_csv(rows, summary):
    out = io.StringIO()
    out.write("﻿")  # BOM so Excel opens Arabic text correctly
    writer = csv.writer(out)
    writer.writerow(HEADERS)
    for row in rows:
        writer.writerow([safe_cell(v) for v in _values(row, summary.total_lessons)])
    return out.getvalue().encode("utf-8")


def to_xlsx(rows, summary, program):
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill

    wb = Workbook()
    ws = wb.active
    ws.title = "Employees"
    ws.append(HEADERS)
    for cell in ws[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="4B2142")
    for row in rows:
        ws.append([safe_cell(v) if isinstance(v, str) else v for v in _values(row, summary.total_lessons)])
    ws.freeze_panes = "A2"
    for col, width in zip("ABCDEFGHIJKLM", (28, 32, 18, 18, 14, 10, 12, 12, 12, 10, 8, 18, 14)):
        ws.column_dimensions[col].width = width

    s = wb.create_sheet("Summary")
    s.append(["program", program.title_en])
    s.append(["generated", timezone.localtime().strftime("%Y-%m-%d %H:%M")])
    for label, value in (
        ("employees", summary.population), ("signed_in", summary.signed_in), ("started", summary.started),
        ("lessons_complete", summary.lessons_complete), ("certified", summary.certified),
        ("certified_percent", summary.certified_pct),
    ):
        s.append([label, value])
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()
