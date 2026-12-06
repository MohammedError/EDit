"""Reports, exports, badges, attempt grants and reminder audiences. All people are fictitious."""

import io

import pytest
from django.urls import reverse
from django.utils import timezone
from openpyxl import load_workbook

from apps.accounts.roles import ACADEMY_ADMIN, CONTENT_EDITOR, VIEWER
from apps.campaigns import audience
from apps.campaigns.models import Campaign
from apps.certificates import services
from apps.learning import content_loader, quiz, reports
from apps.learning import progress as prog
from apps.learning.badges import badges_for
from apps.learning.models import QuizAttempt
from apps.people.models import Employee

from .conftest import make_user

pytestmark = pytest.mark.django_db


@pytest.fixture
def program(db):
    return content_loader.load_program(content_loader.CONTENT_ROOT / "general-awareness", publish=True)


def _link(employee):
    user = make_user(employee.email, full_name=employee.full_name)
    employee.user = user
    employee.save()
    return user


def _certify(user, program):
    for lesson in program.lessons():
        prog.record_check_answer(user, lesson, 0)
    attempt = QuizAttempt.objects.create(user=user, program=program, number=1, score=100, passed=True,
                                         submitted_at=timezone.now())
    return services.issue_for_attempt(attempt)[0]


@pytest.fixture
def activity(roster, program):
    nora, james, layla = roster[0], roster[1], roster[2]
    nora_user = _link(nora)
    _certify(nora_user, program)
    james_user = _link(james)
    prog.record_check_answer(james_user, program.lessons().first(), 0)
    return {"certified": nora, "learning": james, "not_started": layla}


def test_report_counts(activity, program):
    rows, summary = reports.build(program)
    assert summary.population == 4  # active employees only (one inactive in the roster)
    assert (summary.signed_in, summary.started, summary.certified) == (2, 2, 1)
    stages = {r.employee.email: r.stage for r in rows}
    assert stages["nora@example.com"] == "certified"
    assert stages["james@example.com"] == "learning"
    assert stages["layla@example.com"] == "not_started"
    by_dep = {b.label: b for b in reports.breakdown(rows, "department")}
    assert by_dep["IT"].population == 2 and by_dep["IT"].certified == 1


def test_report_page_and_permissions(client, activity, program):
    url = reverse("learning_manage:report", args=[program.slug])
    client.force_login(make_user("editor.r@example.com", CONTENT_EDITOR))
    assert client.get(url).status_code == 403  # editors don't see people's results
    client.force_login(make_user("viewer.r@example.com", VIEWER))
    assert client.get(url).status_code == 200
    assert client.get(reverse("learning_manage:report_export", args=[program.slug, "csv"])).status_code == 403


def test_exports_are_formula_safe(client, activity, program):
    Employee.objects.filter(email="layla@example.com").update(full_name="=HYPERLINK(\"http://x\")")
    client.force_login(make_user("admin.r@example.com", ACADEMY_ADMIN))
    csv_body = client.get(reverse("learning_manage:report_export", args=[program.slug, "csv"])).content.decode("utf-8-sig")
    assert "'=HYPERLINK" in csv_body
    xlsx = client.get(reverse("learning_manage:report_export", args=[program.slug, "xlsx"]))
    sheet = load_workbook(io.BytesIO(xlsx.content))["Employees"]
    names = [row[0].value for row in sheet.iter_rows(min_row=2)]
    assert "'=HYPERLINK(\"http://x\")" in names
    assert client.get(reverse("learning_manage:report_export", args=[program.slug, "exe"])).status_code == 404


def test_report_filters(client, activity, program):
    client.force_login(make_user("admin.f@example.com", ACADEMY_ADMIN))
    hr = Employee.objects.get(email="layla@example.com").department
    response = client.get(reverse("learning_manage:report", args=[program.slug]), {"department": hr.pk})
    assert response.context["summary"].population == 1


def test_grant_attempts_flow(client, roster, program):
    employee = roster[1]
    user = _link(employee)
    admin = make_user("admin.g@example.com", ACADEMY_ADMIN)
    client.force_login(admin)
    url = reverse("learning_manage:grant_attempts", args=[program.slug, employee.pk])
    client.post(url, {"extra": 2, "note": "Was on leave"})
    assert quiz.allowed_attempts(user, program) == program.max_attempts + 2
    client.force_login(make_user("viewer.g@example.com", VIEWER))
    assert client.post(url, {"extra": 1, "note": "x"}).status_code == 403


def test_program_settings_and_publish(client, program):
    client.force_login(make_user("admin.p@example.com", ACADEMY_ADMIN))
    url = reverse("learning_manage:settings", args=[program.slug])
    client.post(url, {"pass_mark": 70, "max_attempts": 2})  # unchecked box -> unpublished
    program.refresh_from_db()
    assert (program.pass_mark, program.max_attempts, program.is_published) == (70, 2, False)
    content_loader.load_program(content_loader.CONTENT_ROOT / "general-awareness")
    program.refresh_from_db()
    assert program.pass_mark == 70  # reloading content keeps admin settings
    assert client.get(reverse("learning_manage:programs")).status_code == 200


def test_badges(activity, program):
    nora = Employee.objects.get(email="nora@example.com").user
    st = quiz.status(nora, program)
    cert = nora.certificates.get()
    earned = {b.key for b in badges_for(nora, program, prog.completed_lesson_ids(nora), st, cert) if b.earned}
    assert {"first-step", "quiz", "perfect", "certified"} <= earned
    assert len([k for k in earned if k.startswith("module-")]) == 4


def test_reminder_skips_certified_employees(activity, program, admin_user):
    campaign = Campaign.objects.create(
        name="Reminder", kind=Campaign.Kind.REMINDER, program=program, created_by=admin_user,
        subject_ar="ت", body_ar="ت", subject_en="R", body_en="R",
    )
    emails = set(audience.eligible_employees(campaign).values_list("email", flat=True))
    assert "nora@example.com" not in emails  # certified
    assert {"james@example.com", "layla@example.com"} <= emails  # in progress / not signed in (user is NULL)


def test_reminder_requires_experience_or_program(admin_client):
    response = admin_client.post(reverse("campaigns:create") + "?kind=reminder", {
        "name": "R", "kind": "reminder", "subject_ar": "ت", "body_ar": "ت", "subject_en": "R", "body_en": "R",
        "audience": "all",
    })
    assert response.status_code == 200
    assert "experience" in response.context["form"].errors


def test_progress_page_shows_badges(client, activity):
    nora = Employee.objects.get(email="nora@example.com").user
    client.force_login(nora)
    html = client.get(reverse("learning:progress")).content.decode()
    assert "badge-tile is-earned" in html
