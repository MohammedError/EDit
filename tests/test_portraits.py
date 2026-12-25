"""Employee portraits (apps/people/portraits.py): identity-preserving preparation, consent and approval before anything
is shown. Synthetic images only: no photograph of anyone is used in tests."""

import csv
import hashlib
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


# ---- Approval follows consent, and leaves a record -----------------------------------------------------------------

def _admin_request(user):
    from django.contrib.messages.storage.fallback import FallbackStorage
    from django.test import RequestFactory

    request = RequestFactory().post("/system-admin/people/portrait/")
    request.user, request.session = user, {}
    request._messages = FallbackStorage(request)
    return request


def _said(request):
    return [str(m) for m in request._messages]


def test_a_portrait_is_approved_only_with_consent_to_be_shown_and_a_note_of_it(db):
    from django.contrib.admin.sites import site

    from apps.core.models import AuditLog

    admin_user = User.objects.create_superuser(email="owner@example.test", password="Owner-pass-1", full_name="Owner")
    agreed = portraits.store(_employee("agreed"), picture(), "a.jpg", "academy", "signed form 24 December 2026")[0]
    no_note = portraits.store(_employee("nonote"), picture(tint=(90, 90, 90)), "b.jpg", "public", "")[0]
    hidden = portraits.store(_employee("hidden"), picture(tint=(60, 60, 60)), "c.jpg", "hidden", "asked not to appear")[0]
    model_admin = site._registry[Portrait]
    request = _admin_request(admin_user)
    model_admin.approve(request, Portrait.objects.all())
    agreed.refresh_from_db(), no_note.refresh_from_db(), hidden.refresh_from_db()
    assert agreed.approved_at and agreed.approved_by == admin_user
    assert no_note.approved_at is None and hidden.approved_at is None
    said = " ".join(_said(request))
    assert "approved 1" in said and "has no consent note" in said and "has not agreed to be shown" in said
    assert list(AuditLog.objects.filter(action="portrait.approved").values_list("target_id", flat=True)) == [str(agreed.pk)]
    model_admin.withdraw(_admin_request(admin_user), Portrait.objects.all())
    agreed.refresh_from_db()
    assert agreed.approved_at is None and AuditLog.objects.filter(action="portrait.withdrawn").count() == 1


def test_changing_who_may_see_a_face_needs_approving_again(db):
    from django.contrib.admin.sites import site

    from apps.core.models import AuditLog

    admin_user = User.objects.create_superuser(email="owner@example.test", password="Owner-pass-1", full_name="Owner")
    portrait = _approved(_employee("widened"), "academy")
    Portrait.objects.filter(pk=portrait.pk).update(consent_note="agreed to the academy only")
    portrait.refresh_from_db()
    model_admin = site._registry[Portrait]
    form_class = model_admin.get_form(_admin_request(admin_user), portrait, change=True)
    data = {"visibility": "public", "consent_note": portrait.consent_note, "focus_x": portrait.focus_x, "focus_y": portrait.focus_y}
    form = form_class(data, instance=portrait)
    assert form.is_valid(), form.errors
    model_admin.save_model(_admin_request(admin_user), form.save(commit=False), form, change=True)
    portrait.refresh_from_db()
    assert portrait.visibility == "public" and portrait.approved_at is None  # widened, so it waits for approval again
    assert portraits.public_portraits() == []
    assert AuditLog.objects.get(action="portrait.consent_changed").details == {"visibility": "public", "approval_cleared": True}


def test_the_import_says_when_a_shown_portrait_has_no_consent_note(tmp_path, person):
    (tmp_path / "a.jpg").write_bytes(picture())
    manifest = tmp_path / "manifest.csv"
    manifest.write_text("email,file,visibility,consent_note\nperson@example.test,a.jpg,academy,\n", encoding="utf-8")
    out = io.StringIO()
    call_command("prepare_portraits", str(tmp_path), "--manifest", str(manifest), stdout=out)
    assert "no consent note, so it cannot be approved until one is added" in out.getvalue()


# ---- Grain, orientation, the verdict, the preview (the owner's quality rules of 25 December 2026) -----------------

def grainy(size=(900, 1200), sigma=20):
    """The same synthetic picture with strong grain added, never a face."""
    from PIL import ImageChops

    image = Image.open(io.BytesIO(picture(size=size))).convert("RGB")
    noise = Image.effect_noise(size, sigma).convert("RGB")
    buffer = io.BytesIO()
    ImageChops.add(image, noise, 1, -128).save(buffer, "JPEG", quality=92)
    return buffer.getvalue()


def turned(size=(1200, 900)):
    """A picture stored on its side with an orientation tag saying so (6: turn it clockwise to view)."""
    image = Image.open(io.BytesIO(picture(size=size))).convert("RGB")
    data = Image.Exif()
    data[274] = 6
    buffer = io.BytesIO()
    image.save(buffer, "JPEG", quality=92, exif=data.tobytes())
    return buffer.getvalue()


def test_grain_and_orientation_are_measured_and_named():
    clean, noisy = portraits.assess(picture()), portraits.assess(grainy())
    assert "noisy" not in clean["flags"] and clean["shown_grain"] < 3
    assert "noisy" in noisy["flags"] and noisy["shown_grain"] > 3 and noisy["grain"] > clean["grain"]
    _, steps = portraits.prepare(grainy(), noisy)
    assert "sharpen" not in [s["step"] for s in steps]  # sharpening would bring the grain out
    found = portraits.assess(turned())
    assert found["orientation"] == 6 and (found["width"], found["height"]) == (900, 1200)
    _, steps = portraits.prepare(turned(), found)
    assert steps[0] == {"step": "upright", "orientation": 6}


def test_the_verdict_says_what_is_ready_improved_or_needs_a_better_original():
    small = portraits.assess(picture(size=(300, 400)))
    assert portraits.verdict(small, portraits.prepare(picture(size=(300, 400)), small)[1]) == ("needs a better original", ["too small"])
    noisy = portraits.assess(grainy())
    assert portraits.verdict(noisy, [])[0] == "needs a better original" and "grainy" in portraits.verdict(noisy, [])[1]
    dark_raw = picture(tint=(10, 10, 10))
    dark = portraits.assess(dark_raw)
    verdict, changed = portraits.verdict(dark, portraits.prepare(dark_raw, dark)[1])
    assert verdict == "improved" and "exposure" in changed
    assert portraits.verdict({"flags": []}, [{"step": "crop"}, {"step": "resize"}]) == ("ready as it is", [])


def test_a_photograph_that_needs_a_better_original_is_not_approved(db):
    from django.contrib.admin.sites import site

    admin_user = User.objects.create_superuser(email="owner@example.test", password="Owner-pass-1", full_name="Owner")
    small = portraits.store(_employee("small"), picture(size=(300, 400)), "s.jpg", "academy", "signed form 24 December 2026")[0]
    request = _admin_request(admin_user)
    site._registry[Portrait].approve(request, Portrait.objects.all())
    small.refresh_from_db()
    assert small.approved_at is None
    assert "needs a better original because the photograph is too small" in " ".join(_said(request))
    assert site._registry[Portrait].quality_verdict(small) == "needs a better original too small"


def test_the_preview_shows_before_and_after_and_touches_no_database(tmp_path, db, django_assert_num_queries):
    source, out = tmp_path / "export", tmp_path / "preview"
    source.mkdir()
    (source / "good.jpg").write_bytes(picture())
    (source / "small.jpg").write_bytes(picture(size=(300, 400)))
    (source / "broken.jpg").write_bytes(b"not a picture")
    (source / "notes.txt").write_text("not looked at", encoding="utf-8")
    before = {p.name: p.read_bytes() for p in source.iterdir()}
    stdout = io.StringIO()
    with django_assert_num_queries(0):
        call_command("prepare_portraits", str(source), "--preview", str(out), stdout=stdout)
    assert {p.name: p.read_bytes() for p in source.iterdir()} == before  # the export is only read
    assert Portrait.objects.count() == 0
    assert sorted(p.name for p in out.iterdir()) == ["002.jpg", "003.jpg", "index.html", "report.md"]  # 001 was not a picture
    sheet = Image.open(out / "002.jpg")
    assert sheet.height == portraits.SIZES["derived"][1] and sheet.width > portraits.SIZES["derived"][0]
    report = (out / "report.md").read_text(encoding="utf-8")
    assert "small.jpg | needs a better original | too small" in report and "not an image" in report
    assert hashlib.sha256(picture()).hexdigest() in report  # each prepared picture traces back to its original
    page = (out / "index.html").read_text(encoding="utf-8")
    assert "http" not in page and page.count("<img") == 2  # nothing is fetched from anywhere
    assert "needs a better original 1" in stdout.getvalue()


def test_a_portrait_is_cached_for_minutes_so_a_withdrawal_is_soon_everywhere(client, person):
    portrait = _approved(person, "public")
    response = client.get(reverse("portrait", args=[portrait.pk, "small"]))
    assert response.status_code == 200 and response["Cache-Control"] == "public, max-age=300"
    Portrait.objects.filter(pk=portrait.pk).update(approved_at=None)
    assert client.get(reverse("portrait", args=[portrait.pk, "small"])).status_code == 404


# ---- The draft manifest: from an authorized export to the consent the owner records --------------------------------

def _read_manifest(path):
    with open(path, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def test_the_draft_manifest_matches_exact_addresses_and_keeps_every_row_hidden(tmp_path, person):
    other = _employee("nophoto")
    source = tmp_path / "export"
    source.mkdir()
    (source / "Person@Example.test.jpg").write_bytes(picture())
    (source / "stranger@example.test.jpg").write_bytes(picture(tint=(90, 90, 90)))
    (source / "IMG_0042.jpg").write_bytes(picture(tint=(60, 60, 60)))
    out, stdout = tmp_path / "manifest.csv", io.StringIO()
    call_command("prepare_portraits", str(source), "--draft-manifest", str(out), stdout=stdout)
    assert _read_manifest(out) == [{"email": "person@example.test", "file": "Person@Example.test.jpg", "visibility": "hidden", "consent_note": ""}]
    said = stdout.getvalue()
    assert "matches no employee record: stranger@example.test" in said
    assert "not named by an address: IMG_0042.jpg" in said
    assert f"current employee without a photograph: {other.email}" in said
    assert Portrait.objects.count() == 0  # a draft stores nothing


def test_the_draft_manifest_reads_a_mapping_and_its_draft_imports_nothing_shown(tmp_path, person):
    from django.contrib.admin.sites import site

    source = tmp_path / "export"
    source.mkdir()
    (source / "a91f3c.jpg").write_bytes(picture())
    mapping = tmp_path / "users.csv"
    mapping.write_text("Name,Email,Avatar\nTest Person,PERSON@example.test,https://assets.example.test/uploads/avatars/a91f3c.jpg\n"
                       "Gone,gone@example.test,uploads/avatars/missing.jpg\n", encoding="utf-8")
    out, stdout = tmp_path / "manifest.csv", io.StringIO()
    call_command("prepare_portraits", str(source), "--draft-manifest", str(out), "--mapping", str(mapping), stdout=stdout)
    assert _read_manifest(out) == [{"email": "person@example.test", "file": "a91f3c.jpg", "visibility": "hidden", "consent_note": ""}]
    assert "file not in the folder: gone@example.test missing.jpg" in stdout.getvalue()
    call_command("prepare_portraits", str(source), "--manifest", str(out), stdout=io.StringIO())
    portrait = Portrait.objects.get()
    admin_user = User.objects.create_superuser(email="owner@example.test", password="Owner-pass-1", full_name="Owner")
    site._registry[Portrait].approve(_admin_request(admin_user), Portrait.objects.all())
    portrait.refresh_from_db()
    assert portrait.visibility == "hidden" and portrait.approved_at is None  # nothing shows before consent is recorded
    assert portraits.public_portraits() == [] and portraits.academy_portraits() == []


def test_the_draft_manifest_reads_a_json_user_list_like_snipe_its(tmp_path, person):
    import json

    from django.core.management.base import CommandError

    source = tmp_path / "export"
    source.mkdir()
    (source / "a91f3c.jpg").write_bytes(picture())
    users = {"total": 3, "rows": [
        {"id": 1, "name": "Test Person", "Email": "Person@Example.test", "avatar": "https://assets.example.test/uploads/avatars/a91f3c.jpg"},
        {"id": 2, "name": "No Photo", "email": "nophoto@example.test", "avatar": None},
        {"id": 3, "name": "Elsewhere", "email": "elsewhere@example.test", "avatar": "uploads/avatars/zz.jpg"},
    ]}
    for shape, data in (("rows", users), ("list", users["rows"])):
        mapping, out, stdout = tmp_path / f"{shape}.json", tmp_path / f"{shape}.csv", io.StringIO()
        mapping.write_text(json.dumps(data), encoding="utf-8")
        call_command("prepare_portraits", str(source), "--draft-manifest", str(out), "--mapping", str(mapping), stdout=stdout)
        assert _read_manifest(out) == [{"email": "person@example.test", "file": "a91f3c.jpg", "visibility": "hidden", "consent_note": ""}]
        assert "file not in the folder: elsewhere@example.test zz.jpg" in stdout.getvalue()
    (tmp_path / "bad.json").write_text(json.dumps([{"name": "No address", "avatar": "x.jpg"}]), encoding="utf-8")
    with pytest.raises(CommandError):
        call_command("prepare_portraits", str(source), "--draft-manifest", str(tmp_path / "bad.csv"), "--mapping", str(tmp_path / "bad.json"))
    assert Portrait.objects.count() == 0
