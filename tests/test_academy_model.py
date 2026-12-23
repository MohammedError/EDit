"""The company academy: one course in several languages, the audience as a rule over the company's own units, and
assignments that keep who was reached and why. Names, units and course text are made up for the tests."""

import json

import pytest
from django.urls import reverse

from apps.courses import assigning, audience, language, learning, services
from apps.courses.models import Assignment, Block, Course, Enrollment
from apps.people.models import Department, JobRole

from .test_course_learning import Taker, author, manager, options, person  # noqa: F401

pytestmark = pytest.mark.django_db


def two_languages(author):  # noqa: F811
    """A course written in Arabic first, with an English version of the same structure."""
    course = services.create_course(author, "دورة تجريبية")
    do = lambda op, **p: services.apply(author, course.pk, op, p)  # noqa: E731
    state = do("course.update", revision=0, data={"title": "دورة تجريبية", "goal": "هدف", "languages": ["en"], "scored": False})["state"]
    lesson = do("lesson.add", title="الدرس")["focus"]["id"]
    question = do("block.add", lesson=lesson, kind="question")["focus"]["id"]
    do("block.update", id=question, revision=Block.objects.get(pk=question).revision,
       data={"prompt": "سؤال", "options": options("b"), "explanation": "شرح"})
    return course, lesson, question, state, do


def test_the_first_language_is_taken_from_what_was_typed(author):  # noqa: F811
    assert services.create_course(author, "دورة").language == "ar"
    assert services.create_course(author, "Course").language == "en"
    assert services.create_course(author, "2026", fallback="en").language == "en"


def test_writing_another_language_keeps_the_structure_shared_and_the_words_apart(author):  # noqa: F811
    course, lesson, question, state, do = two_languages(author)
    assert state["coverage"]["en"]["percent"] == 0
    seen = do("lesson.update", id=lesson, revision=0, title="The lesson", language="en")["state"]
    english = seen["modules"][0]["lessons"][0]
    assert seen["course"]["editing"] == "en" and english["title"] == "The lesson" and english["source"] == "الدرس"
    block = english["blocks"][0]
    assert block["data"]["prompt"] == "" and block["source"].split("\n")[0] == "سؤال" and "شرح" in block["source"] and block["untranslated"]
    # Writing the English words, and moving the right answer while doing so: the move is shared, the words are not.
    data = {**block["data"], "prompt": "A question", "explanation": "Why",
            "options": [{**o, "text": o["key"].upper() + "!", "feedback": "F", "correct": o["key"] == "c"} for o in block["data"]["options"]]}
    seen = do("block.update", id=question, revision=block["revision"], data=data, language="en")["state"]
    shared = Block.objects.get(pk=question)
    assert shared.data["prompt"] == "سؤال" and [o["correct"] for o in shared.data["options"]] == [False, False, True]
    assert shared.texts["en"]["prompt"] == "A question"
    do("course.update", revision=seen["course"]["details_revision"], language="en",
       data={"title": "A sample course", "goal": "A goal", "summary": "", "audience": ""})
    course.refresh_from_db()
    assert course.title == "دورة تجريبية" and course.texts["en"]["title"] == "A sample course"
    found = language.coverage(course, services.tree(course))
    assert found["en"]["percent"] == 100 and found["ar"]["percent"] == 100


def test_only_complete_languages_are_published_as_ready(author):  # noqa: F811
    course, lesson, question, state, do = two_languages(author)
    course.refresh_from_db()
    version, _ = services.publish(author, course.pk, course.revision)
    assert version.snapshot["languages"] == ["ar", "en"] and version.snapshot["ready"] == ["ar"]
    # An English reader of an unfinished English version reads the Arabic one rather than empty words.
    assert language.reading_language(version.snapshot, "en") == "ar"


def test_a_course_in_one_language_publishes_exactly_as_before(author):  # noqa: F811
    course = services.create_course(author, "Course")
    snap = services.snapshot(course)
    assert "languages" not in snap and "ready" not in snap and "texts" not in snap["course"]


def complete_english(do, course, lesson, question):
    do("lesson.update", id=lesson, revision=0, title="The lesson", language="en")
    block = Block.objects.get(pk=question)
    data = language.view("question", block.data, {"prompt": "A question", "explanation": "Why",
                                                  "options": {o["key"]: {"text": o["key"].upper(), "feedback": f"About {o['key']}"} for o in block.data["options"]}})
    do("block.update", id=question, revision=block.revision, data=data, language="en")
    course.refresh_from_db()
    do("course.update", revision=course.details_revision, language="en", data={"title": "A sample course", "goal": "A goal"})
    course.refresh_from_db()


def test_each_employee_reads_the_course_and_its_feedback_in_their_language(client, author):  # noqa: F811
    course, lesson, question, state, do = two_languages(author)
    complete_english(do, course, lesson, question)
    services.publish(author, course.pk, course.revision)
    arabic, english = person("arabic", preferred_language="ar"), person("english", preferred_language="en")
    made, added, left_out = assigning.assign(manager(), course.pk, {"rule": {"everyone": True}})
    assert added == 2 and left_out == 0
    assert dict(made.members.values_list("employee__full_name", "language")) == {"Arabic": "ar", "English": "en"}
    client.force_login(english.user)
    page = client.get(reverse("learn:lesson", args=[course.pk, lesson])).content.decode()
    assert "A question" in page and "سؤال" not in page
    reply = client.post(reverse("learn:answer", args=[course.pk]), json.dumps({"block": question, "answer": ["a"]}), content_type="application/json").json()
    assert reply["feedback"][0]["text"] == "About a" and reply["explanation"] == "Why"
    assert Enrollment.objects.get(employee=english).language == "en"
    client.post(reverse("learn:read_in", args=[course.pk]), {"language": "ar"})
    assert "سؤال" in client.get(reverse("learn:lesson", args=[course.pk, lesson])).content.decode()
    client.force_login(arabic.user)
    assert "سؤال" in client.get(reverse("learn:lesson", args=[course.pk, lesson])).content.decode()


def test_nobody_is_assigned_a_language_that_is_not_ready_unless_the_assigner_says_so(author):  # noqa: F811
    course, lesson, question, state, do = two_languages(author)
    course.refresh_from_db()
    services.publish(author, course.pk, course.revision)
    person("arabic", preferred_language="ar")
    person("english", preferred_language="en")
    _, added, left_out = assigning.assign(manager(), course.pk, {"rule": {"everyone": True}})
    assert (added, left_out) == (1, 1)
    made, added, left_out = assigning.assign(manager(), course.pk, {"rule": {"everyone": True}, "language_policy": "fallback"})
    assert (added, left_out) == (2, 0) and set(made.members.values_list("language", flat=True)) == {"ar"}


def test_a_rule_joins_kinds_with_and_and_units_of_a_kind_with_or(author):  # noqa: F811
    marketing, finance = Department.objects.create(name="Unit A"), Department.objects.create(name="Unit B")
    lead = JobRole.objects.create(name="Role A")
    a = person("a", department=marketing, job_role=lead)
    b = person("b", department=marketing)
    c = person("c", department=finance, job_role=lead)
    reach = lambda rule: set(audience.matching(rule).values_list("full_name", flat=True))  # noqa: E731
    assert reach({"departments": [marketing.pk, finance.pk]}) == {"A", "B", "C"}
    assert reach({"departments": [marketing.pk], "roles": [lead.pk]}) == {"A"}
    assert reach({"roles": [lead.pk], "except": [c.pk]}) == {"A"}
    assert reach({"people": [b.pk]}) == {"B"}
    assert reach({}) == set()
    assert audience.reasons({"departments": [marketing.pk], "roles": [lead.pk]}, [a])[a.pk] == [["departments", "Unit A"], ["roles", "Role A"]]


def test_an_author_sees_the_intended_audience_as_numbers_only(client, author):  # noqa: F811
    unit = Department.objects.create(name="Unit A")
    person("someone", department=unit, preferred_language="en")
    course = services.create_course(author, "Course")
    client.force_login(author)
    reply = client.post(reverse("studio:api_intended", args=[course.pk]), json.dumps({"rule": {"departments": [unit.pk]}}), content_type="application/json")
    body = reply.content.decode()
    assert reply.json()["intended"]["total"] == 1 and "Someone" not in body and "someone@" not in body


def test_starting_structures_are_empty(author):  # noqa: F811
    course = services.create_course(author, "Course", "policy")
    kinds = [b.kind for _, lessons in services.tree(course) for _, blocks in lessons for b in blocks]
    assert kinds == ["text", "acknowledgment"] and course.scored is False
    assert all(not language._said(b.data.get("html", "") + b.data.get("statement", "")) for _, ls in services.tree(course) for _, bs in ls for b in bs)
    assert all(not lesson.title for _, ls in services.tree(course) for lesson, _ in ls)


def test_practice_questions_complete_a_course_without_a_score(client, author):  # noqa: F811
    course = services.create_course(author, "Course", "practice")
    do = lambda op, **p: services.apply(author, course.pk, op, p)  # noqa: E731
    course.refresh_from_db()
    do("course.update", revision=course.details_revision, data={"title": "Course", "goal": "Goal", "scored": False})
    for module, lessons in services.tree(course):
        for lesson, blocks in lessons:
            do("lesson.update", id=str(lesson.pk), revision=lesson.revision, title="Lesson")
            for block in blocks:
                data = {"html": "<p>Situation</p>"} if block.kind == "text" else {"prompt": "What now?", "options": options("a")}
                do("block.update", id=str(block.pk), revision=block.revision, data=data)
    course.refresh_from_db()
    version, _ = services.publish(author, course.pk, course.revision)
    assert version.snapshot["course"]["pass_mark"] is None
    learner = person("learner", preferred_language="en")
    assigning.assign(manager(), course.pk, {"rule": {"everyone": True}})
    taker = Taker(client, learner, type("D", (), {"course": course})())
    for lesson in learning.lessons_of(version.snapshot):
        taker.see(lesson["id"])
        for block in lesson["blocks"]:
            if block["kind"] == "question":
                taker.answer(block["id"], ["b"])  # wrong on purpose
    enrollment = Enrollment.objects.get(employee=learner)
    assert enrollment.completed_at and enrollment.passed_at and enrollment.score is None


def test_newcomers_who_match_are_added_with_their_own_date_unless_the_assigner_said_not_to(client, author):  # noqa: F811
    course = services.create_course(author, "Course")
    course.refresh_from_db()
    services.apply(author, course.pk, "course.update", {"revision": 0, "data": {"title": "Course", "goal": "Goal"}})
    lesson = services.apply(author, course.pk, "lesson.add", {"title": "Lesson"})["focus"]["id"]
    block = services.apply(author, course.pk, "block.add", {"lesson": lesson, "kind": "text"})["focus"]["id"]
    services.apply(author, course.pk, "block.update", {"id": block, "revision": 0, "data": {"html": "<p>Text</p>"}})
    course.refresh_from_db()
    services.publish(author, course.pk, course.revision)
    unit = Department.objects.create(name="Unit A")
    person("first", department=unit, preferred_language="en")
    kept, _, _ = assigning.assign(manager(), course.pk, {"rule": {"departments": [unit.pk]}})
    fixed, _, _ = assigning.assign(manager(), course.pk, {"rule": {"departments": [unit.pk]}, "keep_adding": False})
    joiner = person("joiner", department=unit, preferred_language="en")
    client.force_login(joiner.user)
    assert client.get(reverse("learn:course", args=[course.pk])).status_code == 200
    assert kept.members.filter(employee=joiner).exists() and not fixed.members.filter(employee=joiner).exists()
    assert assigning.add_newcomers() == 0  # already added when they came in
