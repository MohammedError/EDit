"""The Studio: who can write courses, what the draft keeps, what publishing freezes, and what never leaks.

All course text here is placeholder wording made up for the tests.
"""

import io
import json
import re
import zipfile

import pytest
from django.contrib.auth.models import Group
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from PIL import Image

from apps.accounts.models import User
from apps.accounts.roles import COURSE_AUTHOR, has_management_access
from apps.core.models import AuditLog
from apps.courses import blocks, services
from apps.courses.models import Asset, Block, Course, Lesson
from apps.courses.richtext import clean_html
from apps.courses.strings import AR, EN, count

pytestmark = pytest.mark.django_db


def make_author(email, role=COURSE_AUTHOR):
    user = User.objects.create_user(email=email, password="Test-pass-123!", full_name=f"Test {email.split('@')[0]}")
    user.groups.add(Group.objects.get(name=role))
    return user


@pytest.fixture
def author(db):
    return make_author("author@example.test")


@pytest.fixture
def api(client, author):
    client.force_login(author)
    return client


@pytest.fixture
def course(author):
    return services.create_course(author, "Placeholder course", "en")


def send(client, course, op, expect=200, **payload):
    response = client.post(reverse("studio:api_course", args=[course.pk]), json.dumps({"op": op, **payload}),
                           content_type="application/json")
    assert response.status_code == expect, response.content
    return response.json()


def add_lesson(client, course, title="Lesson", **payload):
    return send(client, course, "lesson.add", title=title, **payload)["focus"]["id"]


def add_block(client, course, lesson, kind, data=None, **payload):
    done = send(client, course, "block.add", lesson=lesson, kind=kind, **payload)
    block_id = done["focus"]["id"]
    if data is not None:
        send(client, course, "block.update", id=block_id, revision=0, data=data)
    return block_id


def question(**extra):
    return {"mode": "single", "prompt": "Pick B", "explanation": "SECRET-WHY",
            "options": [{"key": "aaa", "text": "A", "correct": False, "feedback": "SECRET-A"},
                        {"key": "bbb", "text": "B", "correct": True, "feedback": ""}], **extra}


def complete(client, course):
    """The smallest publishable course: one titled lesson with text, and a goal."""
    lesson = add_lesson(client, course)
    add_block(client, course, lesson, "text", {"html": "<p>Placeholder</p>"})
    send(client, course, "course.update", revision=0, data={"title": course.title, "goal": "Placeholder goal", "language": "en"})
    return lesson


def publish(client, course, expect=200, note="", revision=None):
    if revision is None:
        revision = Course.objects.get(pk=course.pk).revision
    response = client.post(reverse("studio:api_publish", args=[course.pk]),
                           json.dumps({"revision": revision, "note": note}), content_type="application/json")
    assert response.status_code == expect, response.content
    return response.json()


# ---- Access -----------------------------------------------------------------------------------------------------

def test_anonymous_visitors_are_sent_to_sign_in_and_the_api_answers_401(client, course):
    assert client.get(reverse("studio:index")).status_code == 302
    response = client.get(reverse("studio:api_course", args=[course.pk]))
    assert response.status_code == 401 and response.json()["error"] == "signed_out"


def test_an_employee_without_the_permission_gets_nothing(client, course):
    client.force_login(User.objects.create_user(email="plain@example.test", password="Test-pass-123!", full_name="Plain"))
    assert client.get(reverse("studio:index")).status_code == 403
    assert client.get(reverse("studio:editor", args=[course.pk])).status_code == 403
    assert client.get(reverse("studio:api_course", args=[course.pk])).status_code == 404


def test_an_author_cannot_reach_another_authors_course(client, course):
    client.force_login(make_author("other@example.test"))
    for name in ("editor", "preview"):
        assert client.get(reverse(f"studio:{name}", args=[course.pk])).status_code == 404
    assert client.post(reverse("studio:archive", args=[course.pk]), {"archived": "1"}).status_code == 404
    send(client, course, "lesson.add", expect=404, title="x")
    publish(client, course, expect=404)
    assert course.title.encode() not in client.get(reverse("studio:index")).content


def test_ids_from_another_course_are_refused(api, author, course):
    other = services.create_course(author, "Second course", "en")
    foreign = add_lesson(api, other)
    for op in ("lesson.update", "lesson.delete", "lesson.move", "lesson.duplicate"):
        send(api, course, op, expect=404, id=foreign, revision=0, title="x")
    send(api, course, "block.add", expect=404, lesson=foreign, kind="text")


def test_a_course_author_has_no_administration_access(api, author):
    assert not has_management_access(author)
    assert api.get("/").url == reverse("studio:index")
    assert api.get(reverse("manage:dashboard")).status_code in {302, 403}


def test_a_content_editor_writes_but_does_not_publish(client):
    user = make_author("editor@example.test", "content_editor")
    client.force_login(user)
    course = services.create_course(user, "Placeholder", "en")
    complete(client, course)
    assert publish(client, course, expect=403)["error"] == "publish_denied"


def test_a_system_admin_can_open_every_course(client, course):
    client.force_login(make_author("root@example.test", "campaign_admin"))
    assert client.get(reverse("studio:editor", args=[course.pk])).status_code == 200


def test_the_public_api_instance_does_not_route_the_studio(client, settings):
    settings.ROOT_URLCONF = "config.urls_api"
    assert client.get("/studio/").status_code == 404


# ---- The draft --------------------------------------------------------------------------------------------------

def test_the_first_milestone_from_title_to_reopened_draft(api):
    response = api.post(reverse("studio:index"), {"title": "  New   course ", "language": "ar"})
    course = Course.objects.get()
    assert response.url == reverse("studio:editor", args=[course.pk]) + "#about" and course.title == "New course"
    first = add_lesson(api, course, "First")
    second = add_lesson(api, course, "Second")
    top = add_block(api, course, first, "text", {"html": "<p>One</p>"})
    bottom = add_block(api, course, first, "text", {"html": "<p>Two</p>"})
    send(api, course, "block.move", id=bottom, index=0)
    send(api, course, "lesson.move", id=second, index=0)
    state = api.get(reverse("studio:api_course", args=[course.pk])).json()["state"]
    lessons = state["modules"][0]["lessons"]
    assert [x["id"] for x in lessons] == [second, first]
    assert [b["id"] for b in lessons[1]["blocks"]] == [bottom, top]
    assert lessons[1]["blocks"][0]["data"] == {"html": "<p>Two</p>"}


def test_a_title_is_required(api):
    response = api.post(reverse("studio:index"), {"title": "   ", "language": "en"})
    assert response.status_code == 400 and not Course.objects.exists()


def test_the_unnamed_first_module_becomes_the_first_one_added(api, course):
    state = send(api, course, "module.add", title="Module A")["state"]
    assert [m["title"] for m in state["modules"]] == ["Module A"]
    assert len(send(api, course, "module.add", title="Module B")["state"]["modules"]) == 2


def test_a_lesson_moves_between_modules(api, course):
    one = send(api, course, "module.add", title="One")["focus"]["id"]
    two = send(api, course, "module.add", title="Two")["focus"]["id"]
    lesson = add_lesson(api, course, module=one)
    state = send(api, course, "lesson.move", id=lesson, module=two, index=0)["state"]
    assert [len(m["lessons"]) for m in state["modules"]] == [0, 1]


@pytest.mark.parametrize("index", [-5, 99, None, "2", True])
def test_odd_positions_are_clamped(api, course, index):
    ids = [add_lesson(api, course, str(n)) for n in range(3)]
    state = send(api, course, "lesson.move", id=ids[1], index=index)["state"]
    assert sorted(x["id"] for x in state["modules"][0]["lessons"]) == sorted(ids)
    assert list(Lesson.objects.order_by("position").values_list("position", flat=True)) == [0, 1, 2]


def test_an_older_copy_never_overwrites_a_newer_one(api, course):
    block = add_block(api, course, add_lesson(api, course), "text", {"html": "<p>New</p>"})
    assert send(api, course, "block.update", expect=409, id=block, revision=0, data={"html": "<p>Old</p>"})["error"] == "conflict"
    assert Block.objects.get(pk=block).data == {"html": "<p>New</p>"}


def test_editing_a_lesson_does_not_conflict_with_editing_the_details(api, course):
    complete(api, course)
    data = {"title": "Renamed", "goal": "g", "language": "en", "pass_mark": 70}
    assert send(api, course, "course.update", revision=1, data=data)["state"]["course"]["pass_mark"] == 70
    send(api, course, "course.update", expect=409, revision=1, data=data)


@pytest.mark.parametrize("mark", [0, 101, "80", True, 7.5])
def test_the_pass_mark_is_checked(api, course, mark):
    send(api, course, "course.update", expect=400, revision=0, data={"title": "x", "pass_mark": mark})


def test_deleting_can_be_undone_in_place(api, course):
    ids = [add_lesson(api, course, str(n)) for n in range(3)]
    block = add_block(api, course, ids[1], "text", {"html": "<p>Kept</p>"})
    assert len(send(api, course, "lesson.delete", id=ids[1])["state"]["modules"][0]["lessons"]) == 2
    send(api, course, "block.update", expect=404, id=block, revision=1, data={})
    lessons = send(api, course, "lesson.restore", id=ids[1])["state"]["modules"][0]["lessons"]
    assert [x["id"] for x in lessons] == ids and lessons[1]["blocks"][0]["data"]["html"] == "<p>Kept</p>"


def test_the_last_module_can_be_deleted_and_restored(api, course):
    module = send(api, course, "module.add", title="Only")["focus"]["id"]
    add_lesson(api, course)
    assert send(api, course, "module.delete", id=module)["state"]["modules"][0]["title"] == ""
    state = send(api, course, "module.restore", id=module)["state"]
    assert [m["id"] for m in state["modules"]] == [module] and len(state["modules"][0]["lessons"]) == 1


def test_a_duplicate_is_independent(api, course):
    lesson = add_lesson(api, course)
    add_block(api, course, lesson, "text", {"html": "<p>Original</p>"})
    twin = send(api, course, "lesson.duplicate", id=lesson)["focus"]["id"]
    copied = Block.objects.get(lesson_id=twin)
    send(api, course, "block.update", id=str(copied.pk), revision=0, data={"html": "<p>Changed</p>"})
    assert Block.objects.get(lesson_id=lesson).data == {"html": "<p>Original</p>"}


def test_an_archived_course_is_read_only(api, course):
    api.post(reverse("studio:archive", args=[course.pk]), {"archived": "1"})
    assert send(api, course, "lesson.add", expect=409, title="x")["error"] == "archived"
    api.post(reverse("studio:archive", args=[course.pk]), {"archived": "0"})
    add_lesson(api, course)


def test_malformed_requests_are_refused_without_a_server_error(api, course):
    url = reverse("studio:api_course", args=[course.pk])
    for body in ("", "[]", "{", '{"op": "drop"}', '{"op": "block.add", "lesson": "no"}', '{"op": "block.update", "id": 5}'):
        assert 400 <= api.post(url, body, content_type="application/json").status_code < 500


# ---- What may be stored -----------------------------------------------------------------------------------------

@pytest.mark.parametrize(("raw", "kept"), [
    ("<p>One</p><script>alert(1)</script>", "<p>One</p>"),
    ('<p onclick="x()">A <b>bold</b> word</p>', "<p>A <strong>bold</strong> word</p>"),
    ('<a href="javascript:alert(1)">x</a>', "<p>x</p>"),
    ('<a href="java\nscript:alert(1)">x</a>', "<p>x</p>"),
    ('<img src=x onerror=alert(1)>text', "<p>text</p>"),
    ("<ul><li>a</li><li>b</li></ul>", "<ul><li>a</li><li>b</li></ul>"),
    ("<ul><li>a<ul><li>b</li></ul></li></ul>", "<ul><li>a</li><li>b</li></ul>"),
    ("<h1>T</h1>loose", "<h3>T</h3><p>loose</p>"),
    ("<p>&lt;script&gt;</p>", "<p>&lt;script&gt;</p>"),
    ("<p><strong>open", "<p><strong>open</strong></p>"),
    ("<p>  </p><p><br></p>", ""),
    ("<svg><style><img src=x></style></svg>ok", "<p>ok</p>"),
])
def test_rich_text_is_rebuilt_from_an_allowlist(raw, kept):
    assert clean_html(raw) == kept
    assert clean_html(kept) == kept


def test_links_keep_their_address_and_open_safely():
    kept = clean_html('<a href="https://example.test/?a=1&b=2" style="x">go</a>')
    assert 'href="https://example.test/?a=1&amp;b=2"' in kept and 'rel="noopener noreferrer"' in kept and "style" not in kept


@pytest.mark.parametrize("kind", blocks.KINDS)
def test_every_kind_survives_junk_and_is_stable(kind):
    for junk in (None, [], "x", {"items": "x", "options": [1, None], "asset": "x", "html": 5, "extra": 1}):
        data = blocks.clean_data(kind, junk)
        assert blocks.clean_data(kind, data) == data and "extra" not in data
    assert blocks.clean_data(kind, blocks.default_data(kind)) is not None


def test_single_answer_questions_keep_one_right_answer():
    options = [{"text": "a", "correct": True}, {"text": "b", "correct": True}]
    assert sum(o["correct"] for o in blocks.clean_data("question", {"options": options})["options"]) == 1
    assert sum(o["correct"] for o in blocks.clean_data("question", {"mode": "multiple", "options": options})["options"]) == 2


# ---- Marking ----------------------------------------------------------------------------------------------------

def test_marking_needs_exactly_the_right_set():
    data = blocks.clean_data("question", {"mode": "multiple", "prompt": "q", "points": 3, "options": [
        {"key": "a", "text": "a", "correct": True}, {"key": "b", "text": "b", "correct": True}, {"key": "c", "text": "c"}]})
    assert blocks.mark(data, ["b", "a"]) | {"feedback": 0, "explanation": 0} == {
        "passed": True, "score": 3, "points": 3, "feedback": 0, "explanation": 0, "cue": []}  # no cue written: none painted
    for wrong in (["a"], ["a", "b", "c"], ["c"]):
        assert not blocks.mark(data, wrong)["passed"]
    for invalid in ([], None, "a", ["z"], [["a"]]):
        with pytest.raises(blocks.InvalidAnswer):
            blocks.mark(data, invalid)


def test_the_right_answer_is_not_in_the_learners_page(api, course):
    lesson = add_lesson(api, course)
    block = add_block(api, course, lesson, "question", question())
    page = api.get(reverse("studio:preview_lesson", args=[course.pk, lesson])).content.decode()
    assert "Pick B" in page and "SECRET" not in page
    # The two options differ only in their key and text, so nothing in the markup marks the right one.
    options = re.findall(r'<label class="choice">.*?</label>', page)
    assert len(options) == 2
    assert options[0].replace("aaa", "bbb").replace("<span>A<", "<span>B<") == options[1]
    url = reverse("studio:preview_answer", args=[course.pk])
    wrong = api.post(url, json.dumps({"block": block, "answer": ["aaa"]}), content_type="application/json").json()
    assert wrong["passed"] is False and wrong["feedback"][0]["text"] == "SECRET-A" and wrong["explanation"] == "SECRET-WHY"
    assert api.post(url, json.dumps({"block": block, "answer": ["bbb"]}), content_type="application/json").json()["passed"]
    assert api.post(url, json.dumps({"block": block, "answer": []}), content_type="application/json").status_code == 400


# ---- Publishing -------------------------------------------------------------------------------------------------

def test_an_unfinished_course_lists_what_is_missing_and_where(api, course):
    lesson = add_lesson(api, course, "")
    block = add_block(api, course, lesson, "question")
    issues = send(api, course, "module.add", title="")["state"]["issues"]
    found = {(i["code"], i["id"]) for i in issues}
    assert {("course_goal", None), ("scoring", None), ("lesson_title", lesson), ("question_prompt", block),
            ("question_options", block)} <= found
    assert publish(api, course, expect=409)["error"] == "not_ready"


def test_the_pass_mark_is_only_needed_with_questions(api, course):
    lesson = complete(api, course)
    assert publish(api, course)["number"] == 1
    add_block(api, course, lesson, "question", question())
    state = send(api, course, "lesson.update", id=lesson, revision=0, title="L")["state"]
    assert [i["code"] for i in state["issues"]] == ["scoring"]  # the author says whether questions are scored
    data = {name: state["course"][name] for name in ("title", "summary", "goal", "audience", "minutes", "cover", "certificate")}
    state = send(api, course, "course.update", revision=state["course"]["details_revision"], data={**data, "scored": True, "pass_mark": None})["state"]
    assert [i["code"] for i in state["issues"]] == ["pass_mark"]
    state = send(api, course, "course.update", revision=state["course"]["details_revision"], data={**data, "scored": False})["state"]
    assert state["issues"] == []  # practice questions need no pass mark


def test_publishing_freezes_a_version_and_edits_stay_in_the_draft(api, course, author):
    lesson = complete(api, course)
    result = publish(api, course, note="First")
    assert result["number"] == 1 and result["state"]["changed"] is False
    assert publish(api, course, expect=409)["error"] == "no_changes"
    state = send(api, course, "lesson.update", id=lesson, revision=0, title="Renamed")["state"]
    assert state["changed"] is True
    first = course.versions.get(number=1)
    assert first.snapshot["modules"][0]["lessons"][0]["title"] == "Lesson" and first.published_by == author
    assert publish(api, course)["number"] == 2
    assert course.versions.get(number=1).digest == first.digest
    assert course.versions.get(number=2).snapshot["modules"][0]["lessons"][0]["id"] == lesson  # same id, so progress can follow
    old = api.get(reverse("studio:preview", args=[course.pk]) + "?version=1").content.decode()
    assert "Lesson" in old and "Renamed" not in old
    assert AuditLog.objects.filter(action="course.published").count() == 2


def test_a_version_cannot_be_changed_or_deleted(api, course):
    complete(api, course)
    publish(api, course)
    version = course.versions.get()
    with pytest.raises(ValueError):
        version.save()
    with pytest.raises(ValueError):
        version.delete()


def test_publishing_refuses_a_draft_that_changed_after_the_review(api, course):
    complete(api, course)
    reviewed = Course.objects.get(pk=course.pk).revision
    add_lesson(api, course)
    assert publish(api, course, expect=409, revision=reviewed)["error"] == "stale_review"


# ---- Uploads ----------------------------------------------------------------------------------------------------

def upload(client, course, kind, name, content, expect=200):
    response = client.post(reverse("studio:api_assets", args=[course.pk]),
                           {"kind": kind, "file": SimpleUploadedFile(name, content)})
    assert response.status_code == expect, response.content
    return response.json()


def picture(fmt="PNG", size=(40, 20), **extra):
    out = io.BytesIO()
    Image.new("RGB", size, "navy").save(out, fmt, **extra)
    return out.getvalue()


def office(*names):
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as archive:
        for name in names:
            archive.writestr(name, "x")
    return out.getvalue()


def test_an_image_is_rebuilt_without_its_metadata(api, course):
    exif = Image.Exif()
    exif[0x010E] = "private note"
    info = upload(api, course, "image", "photo.jpg", picture("JPEG", (3000, 1500), exif=exif))["asset"]
    assert (info["width"], info["height"]) == (2000, 1000)
    response = api.get(reverse("studio:asset", args=[info["id"]]))
    assert b"private note" not in response.content and response["Content-Type"] == "image/jpeg"
    assert response["X-Content-Type-Options"] == "nosniff" and "sandbox" in response["Content-Security-Policy"]


@pytest.mark.parametrize(("kind", "name", "content"), [
    ("image", "a.png", b"<svg onload=alert(1)>"), ("image", "a.svg", b"<svg/>"), ("image", "a.gif", picture("GIF")),
    ("file", "a.pdf", b"MZ not a pdf"), ("file", "a.exe", b"%PDF-1.4"), ("file", "a.html", b"<script>"),
    ("file", "a.docx", b"nope"), ("file", "a.docx", office("word/document.xml", "word/vbaProject.bin")),
    ("file", "a.xlsx", office("word/document.xml")), ("other", "a.pdf", b"%PDF-1.4"),
])
def test_unexpected_files_are_refused(api, course, kind, name, content):
    upload(api, course, kind, name, content, expect=400)
    assert not Asset.objects.exists()


def test_documents_are_accepted_and_downloaded_as_attachments(api, course):
    info = upload(api, course, "file", "ملف.pdf", b"%PDF-1.4 test")["asset"]
    upload(api, course, "file", "b.docx", office("[Content_Types].xml", "word/document.xml"))
    assert api.get(reverse("studio:asset", args=[info["id"]]))["Content-Disposition"].startswith("attachment")


def test_an_asset_is_private_to_its_course(api, client, course, author):
    info = upload(api, course, "image", "a.png", picture())["asset"]
    other = services.create_course(author, "Second", "en")
    block = add_block(api, other, add_lesson(api, other), "image")
    done = send(api, other, "block.update", id=block, revision=0, data={"asset": info["id"], "alt": "x"})
    assert done["data"]["asset"] is None
    client.force_login(make_author("stranger@example.test"))
    assert client.get(reverse("studio:asset", args=[info["id"]])).status_code == 404


# ---- Copy -------------------------------------------------------------------------------------------------------

def test_both_languages_have_the_same_keys_and_shapes():
    assert AR.keys() == EN.keys()
    for key in AR:
        assert type(AR[key]) is type(EN[key]), key
        assert AR[key] and EN[key], key


def test_arabic_counts():
    forms = AR["count_lessons"]
    assert [count(forms, n) for n in (1, 2, 3, 10, 11, 103)] == [
        "درس واحد", "درسان", "3 دروس", "10 دروس", "11 درسا", "103 دروس"]


def test_the_design_rationale_matches_the_real_tokens():
    """Fails when tokens.css or source.md changed and the page was not rebuilt, or a colour pair lost its contrast."""
    from scripts import build_design_rationale as rationale

    assert (rationale.FOLDER / "index.html").read_text(encoding="utf-8") == rationale.build()
