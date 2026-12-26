import io

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from openpyxl import Workbook

from apps.core.models import AuditLog
from apps.people import importer
from apps.people.models import Employee, ImportBatch


def xlsx_bytes(rows):
    wb = Workbook()
    ws = wb.active
    for row in rows:
        ws.append(row)
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def upload(name, content):
    return SimpleUploadedFile(name, content)


ARABIC_HEADERS = ["الاسم", "البريد الإلكتروني", "اللغة", "الإدارة", "الفرع", "المجموعات", "الحالة"]


@pytest.mark.django_db
class TestValidation:
    def test_xlsx_with_arabic_headers_is_parsed(self, admin_user):
        data = xlsx_bytes(
            [
                ARABIC_HEADERS,
                ["نورة أحمد", "Nora@Example.com ", "عربي", "تقنية المعلومات", "الرياض", "مجموعة أ;مجموعة ب", "نشط"],
                ["James Carter", "james@example.com", "English", "IT", "Jeddah", "", "active"],
            ]
        )
        batch = importer.create_batch(upload("staff.xlsx", data), admin_user)
        assert batch.summary["create"] == 2
        first = batch.rows[0]
        assert first["email"] == "nora@example.com"  # trimmed + lower-cased
        assert first["language"] == "ar"
        assert first["groups"] == ["مجموعة أ", "مجموعة ب"]
        assert batch.rows[1]["language"] == "en"

    def test_invalid_and_missing_values_are_reported(self, admin_user):
        csv = (
            "name,email,language\n"
            "Valid Person,valid@example.com,en\n"
            "No Email,,ar\n"
            "Bad Email,not-an-email,ar\n"
            ",noname@example.com,ar\n"
            "Wrong Lang,wl@example.com,french\n"
        ).encode()
        batch = importer.create_batch(upload("staff.csv", csv), admin_user)
        errors = {r["email"] or r["full_name"]: r["errors"] for r in batch.rows}
        assert errors["valid@example.com"] == []
        assert errors["No Email"] == ["email_missing"]
        assert errors["not-an-email"] == ["email_invalid"]
        assert errors["noname@example.com"] == ["name_missing"]
        assert errors["wl@example.com"] == ["language_invalid"]
        assert batch.summary["invalid"] == 4

    def test_duplicates_inside_file_are_detected_case_insensitively(self, admin_user):
        csv = "name,email\nA One,dup@example.com\nA Two,DUP@example.com\n".encode()
        batch = importer.create_batch(upload("staff.csv", csv), admin_user)
        assert [r["action"] for r in batch.rows] == [importer.CREATE, importer.DUPLICATE]
        assert batch.rows[1]["duplicate_of_row"] == 2

    def test_existing_employees_are_updates_not_duplicates(self, admin_user):
        Employee.objects.create(full_name="Old Name", email="known@example.com")
        Employee.objects.create(full_name="Same Person", email="same@example.com", preferred_language="ar")
        csv = "name,email,language\nNew Name,KNOWN@example.com,en\nSame Person,same@example.com,ar\n".encode()
        batch = importer.create_batch(upload("staff.csv", csv), admin_user)
        assert [r["action"] for r in batch.rows] == [importer.UPDATE, importer.UNCHANGED]

    def test_missing_language_defaults_to_arabic_with_warning(self, admin_user):
        batch = importer.create_batch(upload("s.csv", b"name,email\nA Person,a@example.com\n"), admin_user)
        assert batch.rows[0]["language"] == "ar"
        assert "language_defaulted" in batch.rows[0]["warnings"]

    def test_cp1256_csv_from_arabic_excel_is_readable(self, admin_user):
        content = "الاسم,البريد الإلكتروني\nسارة علي,sara@example.com\n".encode("cp1256")
        batch = importer.create_batch(upload("s.csv", content), admin_user)
        assert batch.rows[0]["full_name"] == "سارة علي"

    @pytest.mark.parametrize(
        "name,content,code",
        [
            ("staff.txt", b"name,email\n", "unsupported_type"),
            ("staff.xlsx", b"this is not a zip", "unreadable"),
            ("staff.csv", b"first,second\nx,y\n", "missing_columns"),
            ("staff.csv", b"", "empty"),
        ],
    )
    def test_bad_files_are_rejected(self, admin_user, name, content, code):
        with pytest.raises(importer.ImportFileError) as exc:
            importer.create_batch(upload(name, content), admin_user)
        assert exc.value.code == code

    def test_file_size_limit(self, admin_user, settings):
        settings.IMPORT_MAX_FILE_BYTES = 10
        with pytest.raises(importer.ImportFileError) as exc:
            importer.create_batch(upload("s.csv", b"name,email\nA,a@example.com\n"), admin_user)
        assert exc.value.code == "too_large"


@pytest.mark.django_db
class TestApply:
    def test_apply_creates_updates_and_skips_invalid(self, admin_user):
        Employee.objects.create(full_name="Old Name", email="known@example.com")
        csv = (
            "name,email,language,department,branch,groups\n"
            "New Person,new@example.com,en,Finance,Riyadh,Leaders;Pilot\n"
            "Renamed,known@example.com,en,Finance,,\n"
            "Broken,broken,ar,,,\n"
            "Again,new@example.com,ar,,,\n"
        ).encode()
        batch = importer.create_batch(upload("s.csv", csv), admin_user)
        result = importer.apply_batch(batch)
        assert result == {"created": 1, "updated": 1, "skipped": 2}
        new = Employee.objects.get(email="new@example.com")
        assert new.preferred_language == "en"
        assert new.department.name == "Finance" and new.branch.name == "Riyadh"
        assert sorted(g.name for g in new.groups.all()) == ["Leaders", "Pilot"]
        assert Employee.objects.get(email="known@example.com").full_name == "Renamed"
        assert Employee.objects.count() == 2

    def test_apply_twice_is_refused(self, admin_user):
        batch = importer.create_batch(upload("s.csv", b"name,email\nA,a@example.com\n"), admin_user)
        importer.apply_batch(batch)
        with pytest.raises(importer.ImportFileError):
            importer.apply_batch(batch)
        assert Employee.objects.count() == 1

    def test_employee_created_after_preview_is_not_duplicated(self, admin_user):
        batch = importer.create_batch(upload("s.csv", b"name,email\nA Person,race@example.com\n"), admin_user)
        Employee.objects.create(full_name="Meanwhile", email="race@example.com")
        importer.apply_batch(batch)
        assert Employee.objects.filter(email="race@example.com").count() == 1

    def test_database_rejects_case_variant_duplicates(self):
        from django.db import IntegrityError

        Employee.objects.create(full_name="One", email="case@example.com")
        with pytest.raises(IntegrityError):
            Employee.objects.create(full_name="Two", email="CASE@example.com")


@pytest.mark.django_db
class TestImportViews:
    def test_upload_review_apply_flow(self, admin_client):
        data = xlsx_bytes([["name", "email", "language"], ["Mona Saleh", "mona@example.com", "ar"]])
        response = admin_client.post(reverse("people:import"), {"file": upload("staff.xlsx", data)})
        batch = ImportBatch.objects.get()
        assert response.status_code == 302 and response.url == reverse("people:import_review", args=[batch.pk])
        assert Employee.objects.count() == 0  # nothing changes before confirmation
        review = admin_client.get(response.url + "?show=all")
        assert "mona@example.com" in review.content.decode()
        admin_client.post(response.url, {"apply": "1", "update_existing": "on"})
        assert Employee.objects.filter(email="mona@example.com").exists()
        assert AuditLog.objects.filter(action="employee.import.apply").exists()

    def test_other_admin_cannot_open_someone_elses_batch(self, admin_client, admin_user, client):
        from tests.conftest import make_user
        from apps.accounts.roles import ACADEMY_ADMIN

        batch = importer.create_batch(upload("s.csv", b"name,email\nA,a@example.com\n"), admin_user)
        other = make_user("other.admin@example.com", ACADEMY_ADMIN)
        client.force_login(other)
        assert client.get(reverse("people:import_review", args=[batch.pk])).status_code == 404

    def test_export_neutralises_formulas(self, admin_client):
        Employee.objects.create(full_name="=HYPERLINK(\"http://evil\")", email="formula@example.com")
        body = admin_client.get(reverse("people:export")).content.decode("utf-8-sig")
        assert "'=HYPERLINK" in body


@pytest.mark.django_db
def test_job_roles_and_start_dates_come_from_the_file_and_absent_columns_clear_nothing(admin_user):
    from apps.people.models import JobRole

    csv = "name,email,department,الدور الوظيفي,تاريخ الانضمام\nNew Person,new@example.com,Unit A,Role A,01/03/2026\n".encode()
    importer.apply_batch(importer.create_batch(upload("s.csv", csv), admin_user))
    person = Employee.objects.get(email="new@example.com")
    assert person.job_role == JobRole.objects.get(name="Role A") and str(person.hired_on) == "2026-03-01"
    # A file without those columns leaves what is recorded alone.
    importer.apply_batch(importer.create_batch(upload("s.csv", b"name,email,department\nNew Person,new@example.com,Unit B\n"), admin_user))
    person.refresh_from_db()
    assert person.job_role.name == "Role A" and str(person.hired_on) == "2026-03-01" and person.department.name == "Unit B"


@pytest.mark.django_db
def test_roster_filter_by_email_verification(admin_client):
    from django.utils import timezone

    Employee.objects.create(full_name="Nora Ahmed", email="nora@example.com", email_verified_at=timezone.now())
    Employee.objects.create(full_name="Layla Hassan", email="layla@example.com")
    url = reverse("people:list")
    verified = {e.email for e in admin_client.get(url + "?verified=yes").context["page"].object_list}
    assert verified == {"nora@example.com"}
    unverified = {e.email for e in admin_client.get(url + "?verified=no").context["page"].object_list}
    assert "layla@example.com" in unverified and "nora@example.com" not in unverified
