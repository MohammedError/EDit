"""The painted cue (docs/academy/experience/decisions.md D8): the words of a question's situation that should have
decided it, painted in the situation once the answer is settled.

It is a hint as much as a lesson, so it follows the explanation's rules and one more: the learner's page never has it
before an answer, a scored question shows it only once settled (passed or no attempt left, no retake to come), and a
practice question shows it after every answer. It is written by the author, copied word for word from the situation
in every language, and checked before publishing. Course text here is made up for the tests."""

import json
import re

import pytest
from django.urls import reverse

from apps.courses import blocks, language, learning, services
from apps.courses.models import Block

from .test_course_learning import Draft, Taker, _cache, author, learner, options  # noqa: F401  fixtures and helpers
from .test_course_learning import manager as learning_manager
from .test_course_retakes import days_later

pytestmark = pytest.mark.django_db

SITUATION = "A caller says he is from the bank\nHe asks for the code that just arrived by text"
CUE = "the code that just arrived by text"


def cued(author, *, attempts=2, required=True, pass_mark=60):
    """A published course whose first question has a situation and a cue."""
    d = Draft(author)
    d.change(d.question, {"prompt": "What do you do", "options": options("b"), "points": 3, "attempts": attempts,
                          "required": required, "situation": SITUATION, "cue": CUE, "explanation": "HIDDEN-WHY"})
    d.do("course.update", revision=1, data={"title": "Placeholder course", "goal": "Goal", "language": "en", "pass_mark": pass_mark})
    d.publish()
    d.open()
    return d


def state(page, block):
    """The saved answer the learner's page was given for a question (absent before any answer)."""
    found = re.search(rf'id="a-{block}"[^>]*?data-state="([^"]*)"', page)
    return json.loads(found.group(1).replace("&quot;", '"')) if found else None


# ---- What an author writes -------------------------------------------------------------------------------------------

def test_the_cue_is_kept_as_at_most_three_tidy_phrases():
    data = blocks.clean_data("question", {"cue": " the code \r\n\nthe  code\nfrom the bank\nby text\na fourth one\n"})
    assert data["cue"] == "the code\nfrom the bank\nby text"
    assert blocks.clean_data("question", {})["cue"] == ""
    assert blocks.clean_data("question", {"cue": ["not", "text"]})["cue"] == ""


def test_a_phrase_not_in_the_situation_stops_publishing():
    base = {"prompt": "P", "options": [{"key": "a", "text": "A", "correct": True}, {"key": "b", "text": "B"}],
            "situation": SITUATION}
    assert "question_cue" not in blocks.problems("question", blocks.clean_data("question", {**base, "cue": CUE}), {})
    assert "question_cue" not in blocks.problems("question", blocks.clean_data("question", base), {})
    wrong = blocks.clean_data("question", {**base, "cue": "the code that arrived by email"})
    assert blocks.problems("question", wrong, {}) == ["question_cue"]
    across = blocks.clean_data("question", {**base, "cue": "from the bank He asks"})  # two lines of the situation
    assert blocks.problems("question", across, {}) == ["question_cue"]


def test_every_language_needs_its_own_cue_in_its_own_situation(author):
    d = Draft(author)
    d.change(d.question, {"prompt": "What do you do", "options": options("b"), "situation": SITUATION, "cue": CUE})
    d.do("course.update", revision=1, data={"title": "Placeholder course", "goal": "Goal", "language": "en",
                                            "pass_mark": 60, "languages": ["en", "ar"]})
    arabic = {"prompt": "ماذا تفعل", "options": [{**o, "text": f"خيار {o['key']}", "feedback": "سبب"} for o in options("b")],
              "situation": "يقول المتصل إنه من البنك\nويطلب الرمز الذي وصلك برسالة", "explanation": "الشرح"}
    block = Block.objects.get(pk=d.question)
    services.apply(author, d.course.pk, "block.update", {"id": block.pk, "revision": block.revision, "language": "ar",
                                                         "data": {**arabic, "cue": "الرمز الذي وصلك بالبريد"}})
    block.refresh_from_db()
    assert block.texts["ar"]["cue"] == "الرمز الذي وصلك بالبريد" and block.data["cue"] == CUE  # each language keeps its own
    assert "question_cue" in [i["code"] for i in services.review(d.course)]
    services.apply(author, d.course.pk, "block.update", {"id": block.pk, "revision": block.revision, "language": "ar",
                                                         "data": {**arabic, "cue": "الرمز الذي وصلك برسالة"}})
    block.refresh_from_db()
    assert "question_cue" not in [i["code"] for i in services.review(d.course)]
    seen = language.view("question", block.data, block.texts["ar"])
    assert blocks.mark(seen, ["b"])["cue"] == ["الرمز الذي وصلك برسالة"]  # an Arabic reader is shown the Arabic words


# ---- What the learner's page may know ---------------------------------------------------------------------------------

def test_the_page_has_no_cue_before_an_answer(author, client, learner):
    taker = Taker(client, learner, cued(author))
    page = taker.see(taker.draft.first)
    assert state(page, taker.draft.question) is None
    assert "cue" not in blocks.public_data("question", blocks.clean_data("question", {"situation": SITUATION, "cue": CUE}))
    assert CUE in page  # the words are there as part of the situation, unmarked


def test_a_practice_question_paints_the_cue_after_every_answer(author, client, learner):
    taker = Taker(client, learner, cued(author, attempts=None, required=False))
    taker.see(taker.draft.first)  # opening the lesson enrols, as on the real page
    wrong = taker.answer(taker.draft.question, ["a"])
    assert not wrong["passed"] and wrong["cue"] == [CUE]  # a hint for the next try
    right = taker.answer(taker.draft.question, ["b"])
    assert right["passed"] and right["cue"] == [CUE]


def test_a_scored_question_keeps_the_cue_until_it_is_settled(author, client, learner):
    taker = Taker(client, learner, cued(author, attempts=2))
    taker.see(taker.draft.first)
    first = taker.answer(taker.draft.question, ["a"])
    assert not first["passed"] and first["left"] == 1 and first["cue"] == []  # still open: no hint for the second try
    assert state(taker.see(taker.draft.first), taker.draft.question)["cue"] == []
    last = taker.answer(taker.draft.question, ["c"])
    assert not last["passed"] and last["left"] == 0 and last["cue"] == [CUE]  # settled: now it teaches
    assert state(taker.see(taker.draft.first), taker.draft.question)["cue"] == [CUE]


def test_a_passed_scored_question_shows_the_cue_at_once(author, client, learner):
    taker = Taker(client, learner, cued(author, attempts=2))
    taker.see(taker.draft.first)
    assert taker.answer(taker.draft.question, ["b"])["cue"] == [CUE]


def test_while_a_retake_is_to_come_the_cue_stays_back_with_the_explanation(author, client, learner):
    taker = Taker(client, learner, cued(author, attempts=1))
    d = taker.draft
    taker.see(d.first)
    reply = taker.answer(d.question, ["a"])
    assert reply["retake"] == "later" and reply["explanation"] == "" and reply["cue"] == []
    assert state(taker.see(d.first), d.question)["cue"] == []
    days_later(taker, d.question)
    final = taker.answer(d.question, ["c"])  # the one retake, missed again: nothing more to come
    assert "retake" not in final and final["explanation"] == "HIDDEN-WHY" and final["cue"] == [CUE]


def test_the_page_carries_what_paints_and_says_the_cue(author, client, learner):
    taker = Taker(client, learner, cued(author, attempts=None, required=False))
    page = taker.see(taker.draft.first)
    assert 'data-cue="The words in the situation that decide it"' in page
    assert 'class="activity__situation"' in page


def test_the_preview_marks_with_the_cue_and_the_page_decides_when_to_show_it(author, client):
    d = cued(author, attempts=2)
    client.force_login(author)
    reply = client.post(reverse("studio:preview_answer", args=[d.course.pk]),
                        json.dumps({"block": str(d.question), "answer": ["a"]}), content_type="application/json").json()
    assert reply["cue"] == [CUE]  # the preview stores no attempts, so its page applies the scored rule itself
    script = open("static/studio/js/learner.js", encoding="utf-8").read()
    assert 'const open = form.hasAttribute("data-required") && !reply.passed && !out;' in script


# ---- The builder and the lint -----------------------------------------------------------------------------------------

def _lint():
    import sys
    if "docs/academy/programs" not in sys.path:
        sys.path.insert(0, "docs/academy/programs")
    import lint
    return lint


def _program_question(cue_ar, cue_en):
    namespace = _lint().helpers()
    S = namespace["S"]
    return namespace["question"](
        {"ar": "ماذا تفعل", "en": "What do you do"},
        [{"ar": "أعطيه الرمز", "en": "I give him the code", "correct": False, "fa": "سبب", "fe": "Why"},
         {"ar": "أغلق الخط", "en": "I hang up", "correct": True, "fa": "سبب", "fe": "Why"}],
        situation=S("يقول المتصل إنه من البنك\nويطلب الرمز الذي وصلك برسالة", SITUATION),
        cue=S(cue_ar, cue_en) if cue_en is not None else None, attempts=1)


def test_the_builder_writes_the_cue_in_both_languages():
    block = _program_question("الرمز الذي وصلك برسالة", CUE)
    assert block["ar"]["cue"] == "الرمز الذي وصلك برسالة" and block["en"]["cue"] == CUE
    assert _program_question("", None)["en"]["cue"] == ""


@pytest.mark.parametrize("cue_ar, cue_en, expected", [
    ("الرمز الذي وصلك برسالة", CUE, []),
    ("الرمز الذي وصلك بالبريد", CUE, ["question_cue"]),  # not in the Arabic situation as written
    ("", CUE, ["question_cue"]),  # written in one language only
    ("الرمز\nالبنك\nبرسالة\nالمتصل", "the code\nthe bank\nby text\nA caller", ["question_cue", "question_cue"]),  # four
])
def test_the_lint_checks_the_cue_in_every_language(cue_ar, cue_en, expected):
    lint = _lint()
    block = _program_question(cue_ar, cue_en)
    program = {"title": {"ar": "دورة", "en": "Course"}, "language": "ar", "pass_mark": 60, "modules": [
        {"title": {"ar": "وحدة", "en": "Module"}, "lessons": [{"title": {"ar": "درس", "en": "Lesson"}, "blocks": [block]}]}]}
    found = [f["code"] for f in lint.lint(program) if f["code"] == "question_cue"]
    assert found == expected


# ---- Adding cues to a published course --------------------------------------------------------------------------------

def test_question_data_from_before_the_cue_prints_as_it_always_did():
    old = {"mode": "single", "situation": SITUATION, "prompt": "P", "options": [], "explanation": "", "points": 1,
           "attempts": None, "required": True}
    for cue in ("", CUE):
        assert learning.block_print({"kind": "question", "data": {**old, "cue": cue}}) == learning.block_print({"kind": "question", "data": old})
    assert learning.block_print({"kind": "question", "data": {**old, "prompt": "Q"}}) != learning.block_print({"kind": "question", "data": old})


def test_adding_a_cue_in_a_new_version_keeps_every_learners_work(author, client, learner):
    d = Draft(author)
    asked = {"prompt": "What do you do", "options": options("b"), "points": 3, "attempts": 2, "situation": SITUATION,
             "explanation": "HIDDEN-WHY"}
    d.change(d.question, asked)
    d.do("course.update", revision=1, data={"title": "Placeholder course", "goal": "Goal", "language": "en", "pass_mark": 60})
    d.publish()
    d.open()
    taker = Taker(client, learner, d)
    taker.see(d.first)
    assert taker.answer(d.question, ["a"])["left"] == 1
    d.change(d.question, {**asked, "cue": CUE})
    d.publish()
    learning.move_learners(learning_manager(), d.course.pk)
    moved = taker.enrollment
    standing = learning.Standing(moved.version.snapshot, moved)
    assert moved.version.number == 2
    assert standing.states[d.first] != "empty"  # the lesson still counts as opened
    last = taker.answer(d.question, ["c"])
    assert last["left"] == 0 and last["cue"] == [CUE]  # the earlier attempt still counts, and now the cue teaches


def test_the_lesson_script_declares_every_name_once():
    """A second declaration of a name stops the whole lesson script in the browser (found on 25 December 2026, when a
    cue function shared its name with the painting import)."""
    script = open("static/studio/js/learner.js", encoding="utf-8").read()
    imported = [n.strip().split(" as ")[-1] for group in re.findall(r"^import \{([^}]*)\}", script, re.M) for n in group.split(",")]
    declared = re.findall(r"^(?:async )?function (\w+)|^(?:const|let|var) (\w+)\b", script, re.M)
    names = imported + [a or b for a, b in declared]
    assert sorted(n for n in set(names) if names.count(n) > 1) == []
