"""Designed experiences over a lesson's own content (apps/courses/experiences.py, docs/academy/experience/system.md).
The words below are placeholders made up for the test; real lessons are only named by their keys."""

import importlib
import json
import re

import pytest
from django.apps import apps as django_apps
from django.urls import reverse

from apps.core.models import AuditLog
from apps.courses import experiences, services
from apps.courses.models import CourseVersion, LessonExperience
from apps.courses.services import CourseError
from apps.courses.strings import strings

from .conftest import make_user
from .test_course_learning import Draft, Taker, _cache, author, learner, options  # noqa: F401  fixtures

pytestmark = pytest.mark.django_db
MAP = importlib.import_module("apps.courses.migrations.0015_channel_map_for_verification")
PARTS = importlib.import_module("apps.courses.migrations.0016_experience_parts_and_drafts")
EVERY = importlib.import_module("apps.courses.migrations.0017_experiences_for_every_lesson")
PARTY = {"ar": "الطرف", "en": "the party"}
EXPERIENCE = re.compile(r'<script id="lesson-experience" type="application/json">(.*?)</script>', re.S)


def question(key, routes=("o0", "o1", "o2"), situation="A placeholder situation"):
    return {"id": key, "kind": "question", "data": {"situation": situation, "prompt": "A placeholder question",
                                                     "options": [{"key": k, "text": k} for k in routes]}}


def shaped(lesson_id="lesson-1"):
    """A lesson with the shape the channel map was first designed for, and unfolding details."""
    return {"id": lesson_id, "blocks": [
        question("q1"), {"id": "n1", "kind": "notice", "data": {}}, {"id": "n2", "kind": "notice", "data": {}},
        {"id": "s1", "kind": "steps", "data": {}}, question("q2"), {"id": "n3", "kind": "notice", "data": {}},
        {"id": "d1", "kind": "details", "data": {"items": [{"title": "A"}, {"title": "B"}]}},
        {"id": "r1", "kind": "sources", "data": {}}]}


def parts():
    return [
        {"type": "decisions", "blocks": ["q1", "q2"]},
        {"type": "explorer", "block": "d1"},
        {"type": "channel", "block": "q1", "real": dict(PARTY), "routes": {"o2": "known", "o1": "same", "o0": "same"}},
        {"type": "compare", "blocks": ["n1", "n2"], "real": dict(PARTY)},
        {"type": "channel", "block": "q2", "real": dict(PARTY), "routes": {"o2": "known", "o1": "same", "o0": "act"}},
        {"type": "rule", "block": "n3", "real": dict(PARTY)},
    ]


# ---- The registry of part types ----

def test_parts_that_fit_the_lesson_have_no_problem():
    assert experiences.problems(parts(), shaped()) == []
    assert experiences.offered(shaped()) == ["channel", "compare", "card", "rewrite"]
    assert experiences.offered({"id": "x", "blocks": [question("q1")]}) == ["channel", "rewrite"]


def test_every_way_a_part_stops_fitting_is_named():
    def codes(at, change, languages=("ar", "en")):
        made = parts()
        change(made[at])
        return [p["code"] for p in experiences.problems(made, shaped(), languages) if p["part"] == at]
    assert codes(0, lambda p: p.update(blocks=["q1"])) == ["decisions_blocks"]
    assert codes(0, lambda p: p.update(blocks=["q1", "q1"])) == ["decisions_blocks"]
    assert codes(0, lambda p: p.update(blocks=["q1", "n1"])) == ["decisions_blocks"]
    assert codes(1, lambda p: p.update(block="q1")) == ["explorer_block"]
    assert codes(2, lambda p: p.update(block="n1")) == ["channel_block"]
    assert codes(2, lambda p: p["routes"].pop("o0")) == ["channel_routes"]
    assert codes(2, lambda p: p["routes"].update(o0="teleport")) == ["channel_routes"]
    assert codes(3, lambda p: p.update(blocks=["n1", "s1"])) == ["compare_blocks"]
    assert codes(5, lambda p: p.update(block="q1")) == ["rule_block"]
    assert codes(3, lambda p: p.update(real={"ar": "الطرف"})) == ["real_missing"]
    assert codes(3, lambda p: p.update(real={"ar": "الطرف"}), ("ar",)) == []  # a course offered in Arabic only
    assert codes(3, lambda p: p.update(real={"ar": "الطرف", "en": "the party."})) == ["real_signs"]
    assert codes(3, lambda p: p.update(type="fireworks")) == ["part_type"]
    assert {"part": None, "code": "decisions_twice"} in experiences.problems(parts() + [parts()[0]], shaped())
    assert {"part": None, "code": "too_many"} in experiences.problems(parts() * 3, shaped())


def test_the_first_configuration_is_read_as_parts():
    legacy = {"scenes": [{"type": "message", "block": "q1"}, {"type": "rule", "block": "n3"}]}
    assert [p["type"] for p in experiences.parts_of(legacy)] == ["channel"]  # the rule layer is retired
    assert experiences.parts_of(None) == [] and experiences.parts_of({"parts": "x"}) == []


def test_the_page_gets_the_experience_in_the_language_it_is_read_in(db):
    LessonExperience.objects.create(lesson_id="lesson-1", config={"parts": parts()}, draft={"parts": parts()[:1]})
    seen = experiences.for_lesson(shaped(), "en", strings("en"))
    assert [p["type"] for p in seen["parts"]] == ["channel", "compare", "channel"]  # the retired types are not shown
    assert seen["parts"][0]["real"] == "the party" and seen["words"]["you"] == strings("en")["x_you"]
    assert set(seen["words"]) == set(experiences.WORDS)
    assert experiences.for_lesson(shaped(), "ar", strings("ar"))["parts"][1]["real"] == "الطرف"
    # a draft holding only a retired part has nothing to show, so the preview shows what is published
    assert [p["type"] for p in experiences.for_lesson(shaped(), "en", strings("en"), draft=True)["parts"]] == ["channel", "compare", "channel"]
    assert experiences.for_lesson(shaped("another"), "en", strings("en")) is None  # nothing designed for it
    changed = shaped()
    changed["blocks"][1]["kind"] = "text"  # a later version changed the lesson: only the parts that still fit show
    assert [p["type"] for p in experiences.for_lesson(changed, "en", strings("en"))["parts"]] == ["channel", "channel"]
    LessonExperience.objects.update(active=False)
    assert experiences.for_lesson(shaped(), "en", strings("en")) is None
    LessonExperience.objects.update(active=True, config={"parts": [parts()[3]]})
    assert experiences.for_lesson(changed, "en", strings("en")) is None  # nothing left that fits


def test_the_words_of_every_part_exist_in_both_languages_without_punctuation():
    for code in ("ar", "en"):
        t = strings(code)
        for key in experiences.WORDS:
            assert t[f"x_{key}"] and not re.search(r"[.,;:!?،؛؟'\"()\-]", t[f"x_{key}"]), (code, key)
        for key in [k for k in t if k.startswith("e_")]:
            assert not re.search(r"[.,;:!?،؛؟'\"()\-]", t[key].replace("{n}", "")), (code, key)


# ---- The Creation Center ----

class Lesson(Draft):
    """A placeholder course whose first lesson has two situations, two notices and details."""

    def __init__(self, author):
        super().__init__(author)
        def situation(prompt):
            return {"situation": "A placeholder situation", "prompt": prompt, "options": options("b"), "points": 1}
        self.q1 = self.block(self.first, "question", situation("First placeholder"))
        self.n1 = self.block(self.first, "notice", {"html": "<p>One</p>"})
        self.n2 = self.block(self.first, "notice", {"html": "<p>Two</p>"})
        self.d1 = self.block(self.first, "details", {"items": [{"title": "A", "html": "<p>a</p>"}, {"title": "B", "html": "<p>b</p>"}]})
        self.q2 = self.block(self.first, "question", situation("Second placeholder"))

    def seen(self, state=None):
        return (state or services.state(self.course, self.author))["experiences"][self.first]

    def path(self):
        return [{"type": "card", "block": self.n2, "earlier": []}]


@pytest.fixture
def lesson(author):  # noqa: F811
    return Lesson(author)


def test_the_studio_offers_what_each_lesson_can_carry(lesson):
    state = services.state(lesson.course, lesson.author)
    seen = lesson.seen(state)
    assert {k: v for k, v in seen.items() if k != "names"} == {
        "draft": [], "published": [], "changed": False, "offered": ["channel", "compare", "card", "rewrite"],
        "problems": [], "live": False, "published_at": None}
    assert seen["names"][lesson.q1] == {"name": "First placeholder", "situation": True, "lines": ["A placeholder situation"],
                                        "options": {"a": "A", "b": "B", "c": "C"}}
    assert seen["names"][lesson.n1] == {"name": "One", "rule": "One"} and seen["names"][lesson.d1] == {"name": "A B"}
    assert state["experiences"][lesson.second]["offered"] == []  # one question, no situation, no notice


def test_an_author_builds_a_draft_from_plain_choices_and_nothing_else(lesson):
    raw = [{"type": "decisions", "blocks": [lesson.question, lesson.q1], "extra": "dropped"},  # retired: not stored
           {"type": "fireworks"}, "not a part",
           {"type": "card", "block": "<script>", "earlier": [7], "extra": "dropped"},
           {"type": "channel", "block": lesson.q1, "routes": {"a": "known", "b": "teleport", "c": "act"}, "real": {"en": "  the   party ", "fr": "x"}}]
    state = lesson.do("experience.save", lesson=lesson.first, parts=raw)["state"]
    draft = lesson.seen(state)["draft"]
    assert draft == [{"type": "card", "block": "", "earlier": [""]},
                     {"type": "channel", "block": lesson.q1, "routes": {"a": "known", "c": "act"}, "real": {"en": "the party"}}]
    codes = [p["code"] for p in lesson.seen(state)["problems"]]
    assert codes == ["card_block", "channel_routes"]
    assert lesson.seen(state)["changed"] and not lesson.seen(state)["published"]
    with pytest.raises(CourseError) as refused:
        lesson.do("experience.publish", lesson=lesson.first)
    assert refused.value.code == "experience_problems" and refused.value.status == 409


def test_whoever_may_publish_publishes_and_can_go_back_to_what_is_published(lesson):
    lesson.do("experience.save", lesson=lesson.first, parts=lesson.path())
    state = lesson.do("experience.publish", lesson=lesson.first)["state"]
    seen = lesson.seen(state)
    assert seen["published"] == lesson.path() and not seen["changed"] and seen["published_at"] and not seen["live"]
    row = LessonExperience.objects.get(lesson_id=lesson.first)
    assert row.published_by == lesson.author and row.kind == "designed"
    assert AuditLog.objects.filter(action="experience.published").exists()
    moved = [dict(lesson.path()[0], block=lesson.n1)]
    assert lesson.seen(lesson.do("experience.save", lesson=lesson.first, parts=moved)["state"])["changed"]
    state = lesson.do("experience.discard", lesson=lesson.first)["state"]
    assert lesson.seen(state)["draft"] == lesson.path() and not lesson.seen(state)["changed"]
    lesson.publish()  # the lesson itself is published: the experience is now what employees see
    assert lesson.seen()["live"]


def test_an_editor_who_cannot_publish_courses_cannot_publish_an_experience(db):
    editor = make_user("editor@example.test", "content_editor")
    made = Lesson(editor)
    made.do("experience.save", lesson=made.first, parts=made.path())
    with pytest.raises(CourseError) as refused:
        made.do("experience.publish", lesson=made.first)
    assert refused.value.status == 403 and not LessonExperience.objects.get(lesson_id=made.first).config.get("parts")
    assert services.state(made.course, editor)["course"]["can_publish"] is False


def test_a_lesson_of_another_course_is_not_found(lesson, author):  # noqa: F811
    other = Lesson(author)
    for op in ("experience.save", "experience.publish", "experience.discard"):
        with pytest.raises(CourseError) as refused:
            lesson.do(op, lesson=other.first, parts=[])
        assert refused.value.status == 404
    with pytest.raises(CourseError):
        lesson.do("experience.save", lesson="not a key", parts=[])


def test_employees_see_the_published_experience_and_the_preview_shows_the_draft(lesson, learner, client):  # noqa: F811
    lesson.do("experience.save", lesson=lesson.first, parts=lesson.path())
    lesson.do("experience.publish", lesson=lesson.first)
    lesson.publish()
    lesson.open()
    lesson.do("experience.save", lesson=lesson.first, parts=[{"type": "card", "block": lesson.n1, "earlier": []}])
    taker = Taker(client, learner, lesson)
    page = taker.see(lesson.first)
    assert [p["type"] for p in json.loads(EXPERIENCE.search(page).group(1))["parts"]] == ["card"]
    assert json.loads(EXPERIENCE.search(page).group(1))["parts"][0]["block"] == lesson.n2  # what is published
    assert "experience.js" in page and 'data-block="' + lesson.d1 + '"' in page
    assert "lesson-experience" not in taker.see(lesson.second)
    client.force_login(lesson.author)
    preview = client.get(reverse("studio:preview_lesson", args=[lesson.course.pk, lesson.first])).content.decode()
    assert json.loads(EXPERIENCE.search(preview).group(1))["parts"][0]["block"] == lesson.n1  # the draft


def test_a_retired_part_is_ignored_and_its_stored_row_is_never_changed(lesson, learner, client):  # noqa: F811
    """The path, the explorer and the rule layer were retired in code (refoundation/experiences-review.md): rows that
    hold them stay exactly as stored, and a page simply shows nothing for them."""
    stored = {"parts": [{"type": "decisions", "blocks": [lesson.q1, lesson.q2]}, {"type": "explorer", "block": lesson.d1}]}
    LessonExperience.objects.create(lesson_id=lesson.first, config=stored, draft=stored)
    lesson.publish()
    lesson.open()
    page = Taker(client, learner, lesson).see(lesson.first)
    assert "lesson-experience" not in page and "experience.js" not in page
    row = LessonExperience.objects.get(lesson_id=lesson.first)
    assert row.config == stored and row.draft == stored


# ---- The migrations ----

def _version(author, lesson, number):  # noqa: F811
    course = CourseVersion.objects.first().course if CourseVersion.objects.exists() else services.create_course(author, "Placeholder course")
    return CourseVersion.objects.create(course_id=course.pk, number=number, published_by=author,
                                        snapshot={"modules": [{"lessons": [lesson]}]})


def _map_lesson(lesson_id):
    made = shaped(lesson_id)
    made["blocks"] = [b for b in made["blocks"] if b["kind"] != "details"]
    return made


def test_the_first_map_is_attached_only_to_the_lesson_it_was_designed_for_and_read_as_parts(author):  # noqa: F811
    wrong = _map_lesson(MAP.LESSON)
    wrong["blocks"].pop(3)  # not the shape it was designed for
    _version(author, wrong, 1)
    MAP.attach(django_apps, None)
    assert not LessonExperience.objects.exists()
    right = _map_lesson(MAP.LESSON)
    _version(author, right, 2)
    MAP.attach(django_apps, None)
    row = LessonExperience.objects.get(lesson_id=MAP.LESSON)
    assert row.config["scenes"][0]["real"]["en"] == "the supplier" and row.config["scenes"][2]["routes"]["o0"] == "act"
    PARTS.to_parts(django_apps, None)
    row.refresh_from_db()
    assert [p["type"] for p in row.config["parts"]] == ["channel", "compare", "channel", "rule"]
    assert row.draft == row.config and row.kind == "designed"
    assert experiences.problems(experiences.parts_of(row.config), right) == []
    PARTS.to_scenes(django_apps, None)
    row.refresh_from_db()
    assert [s["type"] for s in row.config["scenes"]] == ["message", "compare", "message", "rule"]
    MAP.detach(django_apps, None)
    assert not LessonExperience.objects.exists()


def test_every_lesson_gets_what_fits_it_and_nothing_else(author):  # noqa: F811
    keys = list(EVERY.LESSONS)
    explored = {"id": keys[0], "blocks": [question("q1"), {"id": "d1", "kind": "details", "data": {"items": [{"title": "A"}, {"title": "B"}]}}, question("q2")]}
    security = keys[1]  # its two situations carry the channel map, keyed by their own blocks
    first, third = [p["block"] for p in EVERY.LESSONS[security] if isinstance(p, dict)]
    with_map = {"id": security, "blocks": [question(first), question("q2"), question(third, ("o0", "o1"))]}  # the third changed
    one = {"id": keys[4], "blocks": [question("q1"), {"id": "t1", "kind": "text", "data": {}}]}  # one question: no path
    kept = {"id": keys[5], "blocks": [question("q1"), question("q2")]}
    stranger = {"id": "not-one-of-them", "blocks": [question("q1"), question("q2")]}
    mapped = _map_lesson(EVERY.WITH_MAP)
    for number, made in enumerate([explored, with_map, one, kept, stranger, mapped], start=1):
        _version(author, made, number)
    LessonExperience.objects.create(lesson_id=keys[5], config={"parts": []}, note="an author made this")
    MAP.attach(django_apps, None)
    PARTS.to_parts(django_apps, None)
    EVERY.attach(django_apps, None)
    rows = {r.lesson_id: r for r in LessonExperience.objects.all()}
    assert set(rows) == {keys[0], security, keys[5], EVERY.WITH_MAP}  # nothing fits one, the stranger is not named
    assert [p["type"] for p in rows[keys[0]].config["parts"]] == ["explorer", "decisions"]
    assert rows[keys[0]].draft == rows[keys[0]].config and rows[keys[0]].published_at
    assert [p.get("block") for p in rows[security].config["parts"]] == [None, first]  # the changed situation is left out
    assert rows[keys[5]].note == "an author made this" and rows[keys[5]].config == {"parts": []}
    assert [p["type"] for p in rows[EVERY.WITH_MAP].config["parts"]] == ["decisions", "channel", "compare", "channel", "rule"]
    assert rows[EVERY.WITH_MAP].draft == rows[EVERY.WITH_MAP].config
    for made in (explored, with_map, mapped):
        assert experiences.problems(experiences.parts_of(rows[made["id"]].config), made) == [], made["id"]
    EVERY.attach(django_apps, None)  # running again changes nothing
    assert [p["type"] for p in LessonExperience.objects.get(lesson_id=EVERY.WITH_MAP).config["parts"]].count("decisions") == 1
    EVERY.detach(django_apps, None)
    assert set(LessonExperience.objects.values_list("lesson_id", flat=True)) == {keys[5], EVERY.WITH_MAP}
    assert [p["type"] for p in LessonExperience.objects.get(lesson_id=EVERY.WITH_MAP).config["parts"]] == ["channel", "compare", "channel", "rule"]


def test_every_lesson_named_is_designed_and_each_map_names_the_party_in_both_languages():
    assert len(EVERY.LESSONS) == 27 and EVERY.WITH_MAP not in EVERY.LESSONS
    for wanted in EVERY.LESSONS.values():
        for part in wanted:
            if isinstance(part, dict):
                assert set(part["real"]) == {"ar", "en"} and not any(experiences.VISIBLE_SIGNS.search(v) for v in part["real"].values())
                assert set(part["routes"].values()) <= set(experiences.ROUTES)


def test_saving_and_publishing_carry_the_retired_parts_untouched(lesson):
    """An author who edits a lesson's experience never loses its stored retired parts (review-code-gate.md M1)."""
    stored = {"parts": [{"type": "decisions", "blocks": [lesson.q1, lesson.q2]}]}
    LessonExperience.objects.create(lesson_id=lesson.first, config=stored, draft=stored)
    lesson.do("experience.save", lesson=lesson.first, parts=lesson.path())
    row = LessonExperience.objects.get(lesson_id=lesson.first)
    assert row.draft["parts"] == lesson.path() + stored["parts"]
    assert lesson.seen()["draft"] == lesson.path()  # the author sees only what can be shown
    lesson.do("experience.publish", lesson=lesson.first)
    row.refresh_from_db()
    assert row.config["parts"] == lesson.path() + stored["parts"]
