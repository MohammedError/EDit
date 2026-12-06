"""Administration of the awareness experience: results, exports, certificates, roles and campaign wiring."""

import pytest
from django.apps import apps as django_apps
from django.contrib.auth.models import Group
from django.urls import reverse
from django.utils import timezone

from apps.accounts.roles import CAMPAIGN_ADMIN, CONTENT_EDITOR, REPORTING_VIEWER, ROLE_PERMISSIONS
from apps.awareness import content, services
from apps.awareness.models import AwarenessCertificate, CertificateEvent, Participation
from apps.campaigns import audience
from apps.campaigns.models import Campaign
from apps.campaigns.rendering import render_campaign_email
from apps.core.models import AuditLog
from apps.people.models import Branch, Department, Employee

from .conftest import make_user

pytestmark = pytest.mark.django_db


@pytest.fixture
def people(db):
    it = Department.objects.create(name="IT")
    hq = Branch.objects.create(name="Riyadh HQ")
    return {
        "done": Employee.objects.create(full_name="Nora Ahmed", email="nora@example.com", department=it, branch=hq),
        "midway": Employee.objects.create(full_name="James Carter", email="james@example.com", department=it),
        "new": Employee.objects.create(full_name="Layla Hassan", email="layla@example.com", branch=hq),
        "former": Employee.objects.create(
            full_name="Former Person", email="former@example.com",
            employment_status=Employee.EmploymentStatus.INACTIVE,
        ),
    }


def journey(employee, *, name=None, scenes=True, passed=False, language="en"):
    participation = services.start_or_resume(
        employee, name=name or employee.full_name, language=language, verified_at=timezone.now()
    )
    if scenes:
        for key in content.scene_keys():
            participation = services.mark_scene(participation, key)
    if passed:
        for key in content.question_keys():
            services.answer(participation, key, content.question(key)["answer"])
        services.submit(participation)
    participation.refresh_from_db()
    return participation


@pytest.fixture
def progress(people):
    return {
        "done": journey(people["done"], name="نورة أحمد", passed=True, language="ar"),
        "midway": journey(people["midway"], scenes=False),
    }


def login(client, role, email=None):
    client.force_login(make_user(email or f"{role}@example.com", role))
    return client


# ---- Results -------------------------------------------------------------------------------------------------


def test_results_show_every_active_employee_and_their_stage(client, progress):
    login(client, REPORTING_VIEWER)
    response = client.get(reverse("awareness_manage:results"))
    assert response.status_code == 200
    rows = {r.employee.email: r for r in response.context["page"].object_list}
    assert set(rows) == {"nora@example.com", "james@example.com", "layla@example.com"}  # not the former employee
    assert rows["nora@example.com"].stage == "passed"
    assert rows["james@example.com"].stage == "scenes"
    assert rows["layla@example.com"].stage == "not_started"
    summary = response.context["summary"]
    assert summary["population"] == 3 and summary["passed"] == 1 and summary["started"] == 2


def test_names_that_differ_from_the_roster_are_flagged(client, people, progress):
    journey(people["new"], name="Somebody Else", scenes=False)
    login(client, REPORTING_VIEWER)
    response = client.get(reverse("awareness_manage:results") + "?mismatch=1")
    flagged = [r.employee.email for r in response.context["page"].object_list]
    # Nora typed her name in Arabic for a Latin roster entry: scripts differ, so it cannot be compared and is not
    # flagged. Layla typed a different Latin name: flagged for a human to check.
    assert flagged == ["layla@example.com"]
    assert response.context["summary"]["mismatches"] == 1


def test_results_filters(client, progress):
    login(client, REPORTING_VIEWER)
    url = reverse("awareness_manage:results")
    passed = client.get(url + "?stage=passed").context["page"].object_list
    assert [r.employee.email for r in passed] == ["nora@example.com"]
    branch = Branch.objects.get(name="Riyadh HQ")
    in_branch = client.get(url + f"?branch={branch.pk}").context["page"].object_list
    assert {r.employee.email for r in in_branch} == {"nora@example.com", "layla@example.com"}
    found = client.get(url + "?q=james").context["page"].object_list
    assert [r.employee.email for r in found] == ["james@example.com"]


def test_reporting_viewers_cannot_export_and_editors_cannot_see_results(client, progress):
    login(client, REPORTING_VIEWER)
    assert client.get(reverse("awareness_manage:results_export")).status_code == 403
    login(client, CONTENT_EDITOR, "editor.aw@example.com")
    assert client.get(reverse("awareness_manage:results")).status_code == 403
    client.logout()
    assert client.get(reverse("awareness_manage:results")).status_code == 302


def test_export_is_excel_safe_and_audited(client, people, progress):
    Employee.objects.filter(pk=people["new"].pk).update(full_name="=HYPERLINK(1)")
    login(client, CAMPAIGN_ADMIN)
    response = client.get(reverse("awareness_manage:results_export") + "?stage=")
    assert response.status_code == 200
    assert response["Content-Type"].startswith("text/csv")
    text = response.content.decode("utf-8")
    assert text.startswith("﻿")
    assert "'=HYPERLINK(1)" in text
    lines = text.strip().splitlines()
    assert len(lines) == 4  # header + 3 active employees
    cert = AwarenessCertificate.objects.get()
    assert cert.public_id in text
    assert AuditLog.objects.filter(action="awareness.results_exported").exists()


# ---- Participant and certificates ----------------------------------------------------------------------------


def test_participant_page_shows_the_journey(client, progress):
    login(client, REPORTING_VIEWER)
    response = client.get(reverse("awareness_manage:participant", args=[progress["done"].pk]))
    assert response.status_code == 200
    html = response.content.decode()
    assert AwarenessCertificate.objects.get().public_id in html
    assert len(response.context["attempts"]) == 1
    # Viewers see the record but not the revoke or reissue forms.
    assert "certificate_revoke" not in html and "/revoke/" not in html


def test_revoking_reopens_the_journey(client, progress):
    cert = AwarenessCertificate.objects.get()
    login(client, CAMPAIGN_ADMIN)
    url = reverse("awareness_manage:certificate_revoke", args=[cert.public_id])
    assert client.post(url, {"reason": ""}).status_code == 302
    cert.refresh_from_db()
    assert cert.is_valid  # a reason is required
    client.post(url, {"reason": "Completed by someone else"})
    cert.refresh_from_db()
    assert cert.status == AwarenessCertificate.Status.REVOKED and cert.revoked_by is not None
    participation = Participation.objects.get(pk=progress["done"].pk)
    assert participation.status == Participation.Status.IN_PROGRESS and participation.completed_at is None
    assert services.stage(participation) == "assessment"
    assert list(cert.events.values_list("action", flat=True)) == ["issued", "revoked"]
    # Answering again earns a new certificate.
    for key in content.question_keys():
        services.answer(participation, key, content.question(key)["answer"])
    result = services.submit(participation)
    assert result["passed"] and result["certificate"]["id"] != cert.public_id


def test_reissuing_corrects_the_name_and_links_the_certificates(client, progress):
    old = AwarenessCertificate.objects.get()
    login(client, CAMPAIGN_ADMIN)
    response = client.post(reverse("awareness_manage:certificate_reissue", args=[old.public_id]),
                           {"holder_name": "Nora Ahmed", "reason": "Name spelled as in the roster"})
    assert response.status_code == 302
    old.refresh_from_db()
    new = AwarenessCertificate.objects.get(status=AwarenessCertificate.Status.VALID)
    assert old.status == AwarenessCertificate.Status.REVOKED and old.replaced_by == new
    assert new.holder_name == "Nora Ahmed" and new.public_id != old.public_id
    assert new.completed_at == old.completed_at
    participation = Participation.objects.get(pk=progress["done"].pk)
    assert participation.status == Participation.Status.PASSED and participation.display_name == "Nora Ahmed"
    assert CertificateEvent.objects.filter(certificate=new, action="reissued").exists()


def test_reissue_rejects_names_with_symbols(client, progress):
    old = AwarenessCertificate.objects.get()
    login(client, CAMPAIGN_ADMIN)
    client.post(reverse("awareness_manage:certificate_reissue", args=[old.public_id]),
                {"holder_name": "Nora <script>", "reason": "x"})
    assert AwarenessCertificate.objects.count() == 1 and AwarenessCertificate.objects.get().is_valid


def test_viewers_cannot_revoke(client, progress):
    cert = AwarenessCertificate.objects.get()
    login(client, REPORTING_VIEWER)
    response = client.post(reverse("awareness_manage:certificate_revoke", args=[cert.public_id]), {"reason": "x"})
    assert response.status_code == 403
    cert.refresh_from_db()
    assert cert.is_valid


def test_certificate_list_search_and_pdf(client, progress):
    cert = AwarenessCertificate.objects.get()
    login(client, REPORTING_VIEWER)
    typed = cert.public_id.lower().replace("-", "")
    response = client.get(reverse("awareness_manage:certificates") + f"?q={typed}")
    assert [c.pk for c in response.context["page"].object_list] == [cert.pk]
    pdf = client.get(reverse("awareness_manage:certificate_pdf", args=[cert.public_id]) + "?lang=en")
    assert pdf.status_code == 200 and pdf.content.startswith(b"%PDF")


def test_navigation_shows_awareness_to_viewers(client):
    login(client, REPORTING_VIEWER)
    html = client.get(reverse("manage:dashboard")).content.decode()
    assert reverse("awareness_manage:results") in html
    assert reverse("awareness_manage:certificates") in html


def test_roster_filter_by_email_verification(client, people, progress):
    login(client, CAMPAIGN_ADMIN)
    url = reverse("people:list")
    verified = {e.email for e in client.get(url + "?verified=yes").context["page"].object_list}
    assert verified == {"nora@example.com", "james@example.com"}
    unverified = {e.email for e in client.get(url + "?verified=no").context["page"].object_list}
    assert "layla@example.com" in unverified and "nora@example.com" not in unverified


# ---- Campaigns -----------------------------------------------------------------------------------------------


def _campaign(kind, admin, **extra):
    return Campaign.objects.create(
        name="Awareness", kind=kind, created_by=admin, experience=services.current_experience(),
        subject_ar="{{course_name}}", body_ar="مرحباً {{first_name}}", cta_label_ar="ابدأ",
        subject_en="{{course_name}}", body_en="Hello {{first_name}}", cta_label_en="Start", **extra,
    )


def test_reminders_skip_people_who_completed_the_experience(progress, admin_user):
    campaign = _campaign(Campaign.Kind.REMINDER, admin_user)
    emails = set(audience.eligible_employees(campaign).values_list("email", flat=True))
    assert emails == {"james@example.com", "layla@example.com"}


def test_invitations_open_the_experience_in_each_language(admin_user, settings):
    settings.AWARENESS_FRONTEND_URL = "https://pages.example.org/EDit/"
    campaign = _campaign(Campaign.Kind.INVITATION, admin_user)
    english = render_campaign_email(campaign, first_name="Sara", language="en")
    arabic = render_campaign_email(campaign, first_name="سارة", language="ar")
    assert english.subject == content.load()["title"]["en"]
    assert arabic.subject == content.load()["title"]["ar"]
    assert 'href="https://pages.example.org/EDit/?lang=en"' in english.html
    assert 'href="https://pages.example.org/EDit/?lang=ar"' in arabic.html


def test_new_invitations_point_to_the_experience(client):
    login(client, CAMPAIGN_ADMIN)
    form = client.get(reverse("campaigns:create") + "?kind=invitation").context["form"]
    assert form.initial["experience"] == services.current_experience()
    assert "{{course_name}}" in form.initial["subject_en"]


# ---- Roles ---------------------------------------------------------------------------------------------------


def test_role_permissions():
    assert "awareness.export_results" in ROLE_PERMISSIONS[CAMPAIGN_ADMIN]
    assert "awareness.revoke_awarenesscertificate" in ROLE_PERMISSIONS[CAMPAIGN_ADMIN]
    assert "awareness.view_results" in ROLE_PERMISSIONS[REPORTING_VIEWER]
    assert "awareness.export_results" not in ROLE_PERMISSIONS[REPORTING_VIEWER]
    assert not [p for p in ROLE_PERMISSIONS[CONTENT_EDITOR] if p.startswith("awareness.")]


def test_old_role_groups_are_renamed_without_losing_members():
    from importlib import import_module

    migration = import_module("apps.accounts.migrations.0003_rename_role_groups")
    # Merge path: the new group already exists (created by sync_roles after migrate).
    old = Group.objects.create(name="academy_admin")
    member = make_user("old.admin@example.com")
    member.groups.add(old)
    migration.forwards(django_apps, None)
    assert not Group.objects.filter(name="academy_admin").exists()
    assert member.groups.filter(name=CAMPAIGN_ADMIN).exists()
    # Rename path: only the old group exists.
    Group.objects.filter(name=REPORTING_VIEWER).delete()
    viewer_group = Group.objects.create(name="viewer")
    member.groups.add(viewer_group)
    migration.forwards(django_apps, None)
    viewer_group.refresh_from_db()
    assert viewer_group.name == REPORTING_VIEWER
