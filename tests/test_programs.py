"""The three programs written in docs/academy/programs: built through the Studio, complete in both languages, free of
punctuation in what people read, and passable from the first lesson to the certificate by an employee in Arabic and in
English. People here are made up for the test."""

import json
from pathlib import Path

import pytest
from django.contrib.auth.models import Group
from django.core.cache import cache
from django.urls import reverse

from apps.accounts.models import User
from apps.courses import assigning, language, learning, services
from apps.courses.models import Course, Enrollment
from apps.people.models import Employee

pytestmark = pytest.mark.django_db
HERE = Path(__file__).resolve().parents[1] / "docs" / "academy" / "programs"
NAMES = ("ai_at_work", "workplace_devices", "security_awareness", "responsible_marketing", "security_awareness_v2",
         "workplace_devices_v2", "marketing_basics_v2", "ai_at_work_v2")


def load(name):
    helpers = {}
    exec((HERE / "build.py").read_text(encoding="utf-8"), helpers)
    space = dict(helpers)
    exec((HERE / f"{name}.py").read_text(encoding="utf-8"), space)
    return helpers, space["PROGRAM"]


@pytest.fixture(autouse=True)
def _cache():
    cache.clear()


@pytest.fixture
def author(db):
    user = User.objects.create_user(email="author@example.test", password="Test-pass-123!", full_name="Test Author")
    user.groups.add(Group.objects.get(name="course_author"))
    return user


def manager():
    user, made = User.objects.get_or_create(email="training@example.test", defaults={"full_name": "Test Training Manager"})
    if made:
        user.groups.add(Group.objects.get(name="campaign_admin"))
    return User.objects.get(pk=user.pk)


def build(name, author):
    helpers, program = load(name)
    course, counts, problems = helpers["build"](program, author.email)
    return helpers, program, course, counts, problems


@pytest.mark.parametrize("name", NAMES)
def test_every_visible_word_is_free_of_punctuation_and_symbols(name):
    helpers, program = load(name)
    assert helpers["check"](helpers["balance"](program)) == []


@pytest.mark.parametrize("name", NAMES)
def test_questions_are_fair(name):
    helpers, program = load(name)
    helpers["balance"](program)
    blocks = [b for m in program["modules"] for les in m["lessons"] for b in les["blocks"]]
    questions = [b for b in blocks if b["kind"] == "question"]
    assert questions
    for b in questions:
        for code in ("ar", "en"):
            q = b[code]
            right = [o for o in q["options"] if o["correct"]]
            assert q["prompt"] and len(q["options"]) >= 3
            assert len(right) == 1 if q["mode"] == "single" else len(right) >= 2
            assert all(o["text"] and o["feedback"] for o in q["options"]), q["prompt"]  # every choice explains itself
        assert [o["key"] for o in b["ar"]["options"]] == [o["key"] for o in b["en"]["options"]]
        assert [o["correct"] for o in b["ar"]["options"]] == [o["correct"] for o in b["en"]["options"]]
    scored = [b for b in questions if b["ar"]["required"]]
    assert scored and all(b["ar"]["attempts"] for b in scored)  # the final questions have a limit
    assert all(not b["ar"]["required"] and b["ar"]["attempts"] is None for b in questions if b not in scored)
    # The right answer is not always in the same place.
    singles = [b for b in questions if b["ar"]["mode"] == "single"]
    places = {next(i for i, o in enumerate(b["ar"]["options"]) if o["correct"]) for b in singles}
    assert len(places) >= 3
    # Every lesson names its sources, except the reflection and the assessment.
    for m in program["modules"]:
        for les in m["lessons"]:
            kinds = [b["kind"] for b in les["blocks"]]
            if "question" in kinds and not any(b["ar"]["required"] for b in les["blocks"] if b["kind"] == "question"):
                if les["title"]["en"] not in {"Questions that uncover the need", "Phone and writing and face to face",
                                               "An upset customer on the phone"}:
                    assert any(b["kind"] == "sources" and b["ar"]["items"] for b in les["blocks"]), les["title"]["en"]
            assert any(b["kind"] == "sources" for b in les["blocks"]), les["title"]["en"]  # every lesson, the assessment too


def test_every_program_has_a_pass_mark():
    assert all(load(n)[1]["pass_mark"] for n in NAMES)


@pytest.mark.parametrize("name", NAMES)
def test_built_as_a_complete_draft_in_both_languages(name, author):
    helpers, program, course, counts, problems = build(name, author)
    assert problems == []
    assert not course.versions.exists() and not course.assignments.exists()  # a draft for review: nothing published or assigned
    assert course.languages == ["ar", "en"] and course.language == "ar"
    covered = language.coverage(course, services.tree(course))
    assert covered["ar"]["percent"] == 100 and covered["en"]["percent"] == 100
    assert course.pass_mark == program["pass_mark"] and course.scored and course.certificate
    assert counts["questions"] == sum(b["kind"] == "question" for m in program["modules"] for les in m["lessons"] for b in les["blocks"])


def test_building_again_replaces_a_draft_but_never_a_published_course(author):
    helpers, program, first, *_ = build("customer_service", author)
    helpers, program, second, *_ = build("customer_service", author)
    assert not Course.objects.filter(pk=first.pk).exists() and Course.objects.filter(title=program["title"]["ar"]).count() == 1
    second.refresh_from_db()
    services.publish(author, second.pk, second.revision)
    with pytest.raises(SystemExit):
        build("customer_service", author)
    assert Course.objects.filter(pk=second.pk).exists()


def test_next_version_rebuilds_the_draft_and_keeps_what_was_published(author, client):
    """Fixing a published course: the next version is built into the same course as a draft. The published version, the
    people who began it and their results stay exactly as they were until the owner publishes and decides to move them."""
    helpers, program, course, *_ = build("security_awareness", author)
    course.refresh_from_db()
    first, _ = services.publish(author, course.pk, course.revision)
    user = User.objects.create_user(email="began-v1@example.test", full_name="Began Version One")
    employee = Employee.objects.create(full_name="Began Version One", email=user.email, user=user, preferred_language="ar")
    assigning.assign(manager(), course.pk, {"rule": {"everyone": True}, "due_on": None, "remind": False, "language_policy": "fallback"})
    take(client, employee, course)
    began = Enrollment.objects.get(employee=employee, course=course)
    assert began.version == first and began.passed_at

    with pytest.raises(SystemExit):  # without NEXT_VERSION a published course is still left alone
        build("security_awareness_v2", author)
    _, nxt = load("security_awareness_v2")
    again, counts, problems = helpers["build"](nxt, author.email, next_version=True)
    assert again.pk == course.pk and problems == []
    assert list(course.versions.values_list("number", flat=True)) == [1]
    assert course.versions.get().digest == first.digest  # what was published did not change
    titles = [lesson.title for _, lessons in services.tree(Course.objects.get(pk=course.pk)) for lesson, _ in lessons]
    assert titles == [les["title"]["ar"] for m in nxt["modules"] for les in m["lessons"]]
    began.refresh_from_db()
    assert began.version == first and began.passed_at  # the learner keeps version one and the result

    again.refresh_from_db()
    second, _ = services.publish(author, again.pk, again.revision)
    assert second.number == 2
    began.refresh_from_db()
    assert began.version == first  # nobody is moved to version two without an explicit decision


def test_next_version_needs_a_published_course(author):
    helpers, program = load("security_awareness_v2")
    with pytest.raises(SystemExit):
        helpers["build"](program, author.email, next_version=True)


def take(client, employee, course, wrong_first=False):
    """Read every lesson and answer every activity as the employee would. Returns the replies to the scored questions."""
    client.force_login(employee.user)
    snap = course.versions.order_by("-number").first().snapshot
    replies = []
    url = lambda name, *args: reverse(f"learn:{name}", args=[course.pk, *args])  # noqa: E731
    for lesson in learning.lessons_of(snap):
        page = client.get(url("lesson", lesson["id"]))
        assert page.status_code == 200
        for block in lesson["blocks"]:
            data = block["data"]
            if block["kind"] == "question":
                right = [o["key"] for o in data["options"] if o["correct"]]
                if wrong_first and data["required"]:
                    wrong = next(o["key"] for o in data["options"] if not o["correct"])
                    miss = client.post(url("answer"), json.dumps({"block": block["id"], "answer": [wrong]}), content_type="application/json").json()
                    assert not miss["passed"] and miss["feedback"] and miss["feedback"][0]["text"]
                reply = client.post(url("answer"), json.dumps({"block": block["id"], "answer": right}), content_type="application/json")
                assert reply.status_code == 200, reply.content
                if data["required"]:
                    replies.append(reply.json())
            elif block["kind"] == "checklist":
                keys = [i["key"] for i in data["items"]]
                assert client.post(url("answer"), json.dumps({"block": block["id"], "answer": keys}), content_type="application/json").status_code == 200
    return replies


@pytest.mark.parametrize("name", NAMES)
@pytest.mark.parametrize("reading", ["ar", "en"])
def test_an_employee_can_take_the_course_to_a_pass(name, reading, author, client):
    helpers, program, course, *_ = build(name, author)
    course.refresh_from_db()
    services.publish(author, course.pk, course.revision)
    user = User.objects.create_user(email=f"reader-{reading}@example.test", full_name="Reader")
    employee = Employee.objects.create(full_name="Reader", email=user.email, user=user, preferred_language=reading)
    assigning.assign(manager(), course.pk, {"rule": {"everyone": True}, "due_on": None, "remind": False, "language_policy": "fallback"})
    first_lesson = learning.lessons_of(course.versions.get().snapshot)[0]
    client.force_login(user)
    page = client.get(reverse("learn:lesson", args=[course.pk, first_lesson["id"]]))
    assert program["title"][reading].split("\n")[0] in page.content.decode()  # the course reads in the employee language
    replies = take(client, employee, course)
    assert replies and all(r["passed"] for r in replies)
    done = Enrollment.objects.get(employee=employee, course=course)
    assert done.completed_at and done.passed_at and done.score == 100


def test_a_wrong_answer_explains_itself_and_uses_an_attempt(author, client):
    helpers, program, course, *_ = build("ai_at_work", author)
    course.refresh_from_db()
    services.publish(author, course.pk, course.revision)
    user = User.objects.create_user(email="second-try@example.test", full_name="Second Try")
    employee = Employee.objects.create(full_name="Second Try", email=user.email, user=user, preferred_language="ar")
    assigning.assign(manager(), course.pk, {"rule": {"everyone": True}, "due_on": None, "remind": False, "language_policy": "fallback"})
    replies = take(client, employee, course, wrong_first=True)
    assert all(r["passed"] for r in replies)  # right on the second of two attempts
    assert all(r.get("left") == 0 for r in replies if "left" in r)
    done = Enrollment.objects.get(employee=employee, course=course)
    assert done.passed_at and done.score == 100
