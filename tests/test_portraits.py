"""Employee portraits (apps/people/portraits.py): identity-preserving preparation, consent and approval before anything
is shown. Synthetic images only: no photograph of anyone is used in tests."""

import csv
import io

import pytest
from django.core.management import call_command
from django.urls import reverse
from PIL import Image

from apps.accounts.models import User
from apps.people import portraits
from apps.people.models import Employee, Portrait

pytestmark = pytest.mark.django_db


def picture(size=(900, 1200), tint=(128, 128, 128), quality=92, fmt="JPEG", exif=False):
    """A synthetic test picture: a smooth gradient with detail, never a face."""
    base = Image.linear_gradient("L").resize(size).convert("RGB")
    overlay = Image.new("RGB", size, tint)
    image = Image.blend(base, overlay, 0.5)
    for x in range(0, size[0], 40):  # some edges, so sharpness is measurable
        image.paste((20, 20, 20), (x, 0, x + 3, size[1]))
    buffer = io.BytesIO()
    extra = {}
    if exif:
        data = Image.Exif()
        data[0x010F] = "Camera maker"
        extra["exif"] = data.tobytes()
    image.save(buffer, fmt, quality=quality, **extra)
    return buffer.getvalue()


@pytest.fixture
def person(db):
    user = User.objects.create_user(email="person@example.test", password="Strong-pass-123", full_name="Test Person")
    return Employee.objects.create(full_name="Test Person", email=user.email, user=user, preferred_language="en",
                                   source=Employee.Source.ACADEMY, account_status=Employee.AccountStatus.ACTIVE)


def test_findings_are_measured_not_guessed():
    clean = portraits.assess(picture())
    assert "low_resolution" not in clean["flags"] and clean["width"] == 900
    assert "low_resolution" in portraits.assess(picture(size=(300, 380)))["flags"]
    assert "dark" in portraits.assess(picture(tint=(20, 20, 20)))["flags"]
    assert "colour_cast" in portraits.assess(picture(tint=(230, 90, 60)))["flags"]
    assert "heavy_compression" in portraits.assess(picture(quality=20))["flags"]


def test_preparation_only_takes_gentle_global_steps_and_the_same_frame_for_everyone():
    raw = picture(tint=(230, 90, 60), exif=True)
    found = portraits.assess(raw)
    out, steps = portraits.prepare(raw, found)
    kinds = [s["step"] for s in steps]
    assert set(kinds) <= {"white_balance", "exposure", "contrast", "sharpen", "crop", "resize"}
    balance = next(s for s in steps if s["step"] == "white_balance")
    assert all(0.92 <= g <= 1.08 for g in balance["gains"])  # never more than 8 percent per channel
    derived = Image.open(io.BytesIO(out["derived"]))
    assert derived.format == "WEBP" and derived.size == (480, 600)  # 4 by 5 for everyone
    assert not derived.getexif()  # no metadata leaves with it
    small = Image.open(io.BytesIO(portraits.prepare(picture(size=(200, 250)), portraits.assess(picture(size=(200, 250))))[0]["derived"]))
    assert small.size == (300, 375)  # enlarged at most one and a half times, never invented detail


def test_the_original_is_kept_exactly_and_a_new_photograph_is_approved_again(person):
    raw = picture()
    portrait, changed = portraits.store(person, raw, "person.jpg", "public")
    assert changed and bytes(portrait.original) == raw and portrait.approved_at is None
    portrait.approved_at = person.created_at
    portrait.save()
    assert portraits.store(person, raw, "person.jpg", "public") == (portrait, False)  # the same file changes nothing
    replaced, changed = portraits.store(person, picture(tint=(150, 140, 130)), "new.jpg", "public")
    assert changed and replaced.approved_at is None


def test_nothing_is_shown_before_approval_and_only_where_agreed(client, person):
    portrait, _ = portraits.store(person, picture(), "person.jpg", "academy")
    url = reverse("portrait", args=[portrait.pk, "small"])
    assert client.get(url).status_code == 404  # not approved
    Portrait.objects.filter(pk=portrait.pk).update(approved_at=person.created_at)
    assert client.get(url).status_code == 404  # academy only: not for visitors
    client.force_login(person.user)
    assert client.get(url).status_code == 200
    client.logout()
    Portrait.objects.filter(pk=portrait.pk).update(visibility="public")
    response = client.get(url)
    assert response.status_code == 200 and response["Content-Type"] == "image/webp"
    Employee.objects.filter(pk=person.pk).update(account_status=Employee.AccountStatus.DISABLED)
    assert client.get(url).status_code == 404  # someone switched off is not shown
    assert client.get(reverse("portrait", args=[portrait.pk, "original"])).status_code == 404  # never the original


def test_the_welcome_shows_only_approved_public_portraits_and_no_names(client, person):
    portrait, _ = portraits.store(person, picture(), "person.jpg", "public")
    assert reverse("portrait", args=[portrait.pk, "small"]) not in client.get("/").content.decode()
    Portrait.objects.filter(pk=portrait.pk).update(approved_at=person.created_at)
    page = client.get("/").content.decode()
    assert reverse("portrait", args=[portrait.pk, "small"]) in page and "Test Person" not in page


def test_the_manifest_never_guesses_who_a_photograph_belongs_to(tmp_path, person):
    (tmp_path / "a.jpg").write_bytes(picture())
    (tmp_path / "b.jpg").write_bytes(picture(tint=(90, 90, 90)))
    manifest = tmp_path / "manifest.csv"
    with open(manifest, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["email", "file", "visibility", "consent_note"])
        writer.writerow(["Person@Example.test", "a.jpg", "public", "agreed by email 24 December 2026"])
        writer.writerow(["someone.else@example.test", "b.jpg", "public", ""])
        writer.writerow(["person@example.test", "missing.jpg", "nonsense", ""])
    call_command("prepare_portraits", str(tmp_path), "--manifest", str(manifest), "--report", str(tmp_path / "r.md"))
    assert Portrait.objects.count() == 1
    portrait = Portrait.objects.get()
    assert portrait.employee == person and portrait.visibility == "public" and portrait.approved_at is None
    report = (tmp_path / "r.md").read_text(encoding="utf-8")
    assert "no matching employee record" in report and "file not found" in report
    assert (tmp_path / "a.jpg").read_bytes() == picture()  # the source folder is only read


# ---- The people of EVES ARTS on the learner's home ----------------------------------------------------------------

def _employee(name, **extra):
    user = User.objects.create_user(email=f"{name}@example.test", full_name=f"{name.title()} Sample", preferred_language="en")
    fields = {"source": Employee.Source.ACADEMY, "account_status": Employee.AccountStatus.ACTIVE, "preferred_language": "en"}
    return Employee.objects.create(full_name=f"{name.title()} Sample", email=user.email, user=user, **{**fields, **extra})


def _approved(employee, visibility="academy"):
    portrait, _ = portraits.store(employee, picture(), f"{employee.pk}.jpg", visibility)
    Portrait.objects.filter(pk=portrait.pk).update(approved_at=employee.created_at)
    return portrait


def test_the_people_of_eves_arts_appear_from_five_and_never_alone(db):
    viewer = _employee("viewer")
    people = [_employee(f"colleague{i}") for i in range(4)]
    for person in people:
        _approved(person)
    _approved(_employee("hidden"), "hidden")  # agreed to nothing being shown
    portraits.store(_employee("waiting"), picture(), "w.jpg", "academy")  # not approved yet
    _approved(_employee("former", employment_status=Employee.EmploymentStatus.INACTIVE))
    _approved(viewer)  # never one's own face in the band
    assert portraits.academy_portraits(viewer) == []  # four who count: nobody stands alone, so nothing
    _approved(_employee("public"), "public")  # public includes the academy
    shown = portraits.academy_portraits(viewer)
    assert len(shown) == 5 and all(set(p) == {"url"} for p in shown)


def test_the_home_shows_the_faces_without_names_and_only_to_signed_in_employees(client, db):
    viewer = _employee("viewer")
    people = [_employee(f"colleague{i}") for i in range(5)]
    for person in people:
        _approved(person)
    client.force_login(viewer.user)
    page = client.get(reverse("learn:home")).content.decode()
    assert "The people of EVES ARTS" in page and page.count('<img src="/portraits/') == 5
    assert not any(person.full_name in page or person.email in page for person in people)
    first = portraits.academy_portraits(viewer)[0]["url"]
    assert client.get(first).status_code == 200  # a signed-in employee may see an academy portrait
    client.logout()
    assert client.get(first).status_code == 404  # a visitor may not
    assert "/portraits/" not in client.get("/").content.decode()  # and the welcome shows only public ones (none here)
