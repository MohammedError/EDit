"""The card that grows lesson by lesson and the draft that improves (apps/courses/experiences.py). The words are
placeholders made up for the test; real lessons are only named by their keys."""

import importlib
import json
import re

import pytest
from django.apps import apps as django_apps

from apps.courses import experiences, services
from apps.courses.models import CourseVersion, LessonExperience
from apps.courses.strings import strings

from .test_course_learning import Draft, Taker, _cache, author, learner, options  # noqa: F401  fixtures

pytestmark = pytest.mark.django_db
CARD = importlib.import_module("apps.courses.migrations.0018_card_and_draft")
EXPERIENCE = re.compile(r'<script id="lesson-experience" type="application/json">(.*?)</script>', re.S)


def notice(key, *paragraphs, english=None):
    block = {"id": key, "kind": "notice", "data": {"html": "".join(f"<p>{p}</p>" for p in paragraphs)}}
    if english:
        block["texts"] = {"en": {"html": "".join(f"<p>{p}</p>" for p in english)}}
    return block


def drafted(key, situation="مسودة تقول نصا تجريبيا\nوسطر آخر", english="A draft says a placeholder\nAnd another line", mode="single"):
    return {"id": key, "kind": "question", "data": {"situation": situation, "prompt": "سؤال", "mode": mode,
                                                     "options": [{"key": "a", "text": "أ"}, {"key": "b", "text": "ب"}]},
            "texts": {"en": {"situation": english}}}


def lessons():
    first = {"id": "l1", "blocks": [notice("r1", "القاعدة الأولى", "قاعدة أولى تجريبية", english=["Rule one", "A first placeholder rule"])]}
    second = {"id": "l2", "blocks": [drafted("q1"), notice("r2", "القاعدة الثانية", "قاعدة ثانية تجريبية", english=["Rule two", "A second placeholder rule"])]}
    return first, second


def test_a_card_gathers_the_rules_of_earlier_lessons_from_their_own_notices(db):
    first, second = lessons()
    every = experiences.course_blocks([first, second])
    card = {"type": "card", "block": "r2", "earlier": ["r1"]}
    assert experiences.problems([card], second, ("ar", "en"), every) == []
    assert experiences.part_problems({**card, "block": "q1"}, {b["id"]: b for b in second["blocks"]}, ("ar",), every) == ["card_block"]
    for earlier in (["r2"], ["r1", "r1"], ["q1"], ["missing"], "r1"):
        assert experiences.part_problems({**card, "earlier": earlier}, {b["id"]: b for b in second["blocks"]}, ("ar",), every) == ["card_earlier"], earlier
    LessonExperience.objects.create(lesson_id="l2", config={"parts": [card]})
    seen = experiences.for_lesson(second, "en", strings("en"), course=every)
    assert seen["parts"] == [{"type": "card", "block": "r2", "rules": ["A first placeholder rule"]}]
    assert experiences.for_lesson(second, "ar", strings("ar"), course=every)["parts"][0]["rules"] == ["قاعدة أولى تجريبية"]
    assert experiences.for_lesson(second, "en", strings("en"), course={b["id"]: b for b in second["blocks"]}) is None  # r1 gone
    assert {"card", "card_new"} <= set(seen["words"])


def test_the_draft_line_must_be_there_in_every_language(db):
    _, second = lessons()
    blocks = {b["id"]: b for b in second["blocks"]}
    part = {"type": "rewrite", "block": "q1", "line": 0}
    assert experiences.problems([part], second) == []
    assert experiences.part_problems({**part, "line": 1}, blocks) == []
    for wrong in (2, -1, "0", True, None):
        assert experiences.part_problems({**part, "line": wrong}, blocks) == ["rewrite_line"], wrong
    short = {"q1": drafted("q1", english="A draft in one line")}
    assert experiences.part_problems({**part, "line": 1}, short) == ["rewrite_line"]  # English has one line only
    assert experiences.part_problems(part, {"q1": drafted("q1", mode="multiple")}) == ["rewrite_block"]
    assert experiences.part_problems({**part, "block": "r2"}, blocks) == ["rewrite_block"]
    LessonExperience.objects.create(lesson_id="l2", config={"parts": [part]})
    assert experiences.for_lesson(second, "en", strings("en"))["parts"][0]["draft"] == "A draft says a placeholder"
    assert experiences.for_lesson(second, "ar", strings("ar"))["parts"][0]["draft"] == "مسودة تقول نصا تجريبيا"
    assert "card" in experiences.offered(second) and "rewrite" in experiences.offered(second)


def test_an_author_builds_both_in_the_studio_and_employees_see_them(author, learner, client):  # noqa: F811
    made = Draft(author)
    rule = made.block(made.first, "notice", {"html": "<p>Rule one</p><p>A first placeholder rule</p>"})
    situation = made.block(made.second, "question", {"situation": "A draft says a placeholder\nAnd more", "prompt": "Pick b", "options": options("b")})
    second_rule = made.block(made.second, "notice", {"html": "<p>Rule two</p><p>A second placeholder rule</p>"})
    state = made.do("experience.save", lesson=made.second, parts=[
        {"type": "card", "block": second_rule, "earlier": [rule, "<script>", made.question]},
        {"type": "rewrite", "block": situation, "line": "two"}])["state"]
    seen = state["experiences"][made.second]
    assert seen["draft"] == [{"type": "card", "block": second_rule, "earlier": [rule, "", made.question]},
                             {"type": "rewrite", "block": situation, "line": 0}]
    assert [p["code"] for p in seen["problems"]] == ["card_earlier"]
    assert seen["names"][situation]["lines"] == ["A draft says a placeholder", "And more"]
    assert state["experiences"][made.first]["names"][rule]["rule"] == "A first placeholder rule"
    made.do("experience.save", lesson=made.second, parts=[{"type": "card", "block": second_rule, "earlier": [rule]},
                                                          {"type": "rewrite", "block": situation, "line": 0}])
    made.do("experience.publish", lesson=made.second)
    made.publish()
    made.open()
    page = Taker(client, learner, made).see(made.second)
    parts = json.loads(EXPERIENCE.search(page).group(1))["parts"]
    assert parts == [{"type": "card", "block": second_rule, "rules": ["A first placeholder rule"]},
                     {"type": "rewrite", "block": situation, "line": 0, "draft": "A draft says a placeholder"}]


def _version(author, lessons_, number):  # noqa: F811
    course = CourseVersion.objects.first().course if CourseVersion.objects.exists() else services.create_course(author, "Placeholder course")
    return CourseVersion.objects.create(course_id=course.pk, number=number, published_by=author,
                                        snapshot={"modules": [{"lessons": lessons_}]})


def test_the_migration_builds_the_card_in_order_and_the_draft_where_it_fits(author):  # noqa: F811
    def lesson(key, *blocks):
        return {"id": key, "blocks": list(blocks)}
    security = [lesson(k, notice(f"r{i}", f"القاعدة {i}", f"قاعدة {i}")) for i, k in enumerate(CARD.SECURITY)]
    security[0]["blocks"] = [notice("r0", "كل درس يضيف قاعدة إلى بطاقة توقف وتحقق وهذه أولاها", "قاعدة 0")]
    security[4]["blocks"] = [notice("r4", "تنبيه بلا قاعدة")]  # the fifth lost its rule: the card ends before it
    marketing = [lesson(k, drafted(q)) for k, q in CARD.REWRITES.items()]
    marketing[1]["blocks"] = [drafted(CARD.REWRITES[marketing[1]["id"]], situation="سطر لم يعد مسودة")]
    _version(author, security + marketing, 1)
    LessonExperience.objects.create(lesson_id=CARD.SECURITY[1], config={"parts": [{"type": "decisions", "blocks": ["x", "y"]}]},
                                    draft={"parts": [{"type": "decisions", "blocks": ["x", "y"]}]})
    CARD.attach(django_apps, None)
    rows = {r.lesson_id: r for r in LessonExperience.objects.all()}
    cards = {k: next(p for p in rows[k].config["parts"] if p["type"] == "card") for k in CARD.SECURITY[:4]}
    assert [len(c["earlier"]) for c in cards.values()] == [0, 1, 2, 3]
    assert cards[CARD.SECURITY[3]]["earlier"] == ["r0", "r1", "r2"]
    assert not any(k in rows for k in CARD.SECURITY[4:])
    assert [p["type"] for p in rows[CARD.SECURITY[1]].config["parts"]] == ["decisions", "card"]
    assert rows[CARD.SECURITY[1]].draft == rows[CARD.SECURITY[1]].config
    keys = list(CARD.REWRITES)
    assert rows[keys[0]].config["parts"] == [{"type": "rewrite", "block": CARD.REWRITES[keys[0]], "line": 0}]
    assert keys[1] not in rows and keys[2] in rows
    CARD.attach(django_apps, None)  # running again changes nothing
    assert [p["type"] for p in LessonExperience.objects.get(lesson_id=CARD.SECURITY[1]).config["parts"]] == ["decisions", "card"]
    CARD.detach(django_apps, None)
    assert list(LessonExperience.objects.values_list("lesson_id", flat=True)) == [CARD.SECURITY[1]]
    assert LessonExperience.objects.get().config["parts"] == [{"type": "decisions", "blocks": ["x", "y"]}]
