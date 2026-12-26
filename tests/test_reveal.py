"""Predict, then reveal (docs/academy/refoundation/creative-direction.md): a paragraph or notice can wait until the learner
answers the practice question before it. Presentation only: it changes when a paragraph is read, never what is read
or asked, so it keeps every learner's work, and it never follows a scored question, whose explanation may wait."""

import importlib.util
from pathlib import Path

from django.template.loader import render_to_string

from apps.courses import blocks, learning
from apps.courses.strings import strings
from apps.courses.views import mark_reveals

ROOT = Path(__file__).resolve().parent.parent
_SPEC = importlib.util.spec_from_file_location("course_lint_reveal", ROOT / "docs" / "academy" / "programs" / "lint.py")
lint = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(lint)
BASE = lint.helpers()


def _q(pk, required=False, state=None):
    item = {"id": pk, "kind": "question", "data": {"required": required}}
    if state:
        item["state"] = state
    return item


def _p(pk, reveal=True, kind="text"):
    return {"id": pk, "kind": kind, "data": {"html": "<p>x</p>", **({"reveal": True} if reveal else {})}}


def test_only_on_is_stored_and_unknown_values_are_dropped():
    assert "reveal" not in blocks.clean_data("text", {"html": "<p>a</p>"})
    assert "reveal" not in blocks.clean_data("text", {"html": "<p>a</p>", "reveal": "yes"})
    assert blocks.clean_data("text", {"html": "<p>a</p>", "reveal": True})["reveal"] is True
    assert blocks.clean_data("notice", {"html": "<p>a</p>", "reveal": True})["reveal"] is True


def test_a_reveal_keeps_every_learners_work():
    with_reveal, without = _p("b1"), _p("b1", reveal=False)
    assert learning.block_print(with_reveal) == learning.block_print(without)
    assert learning.lesson_print({"blocks": [with_reveal]}) == learning.lesson_print({"blocks": [without]})


def test_a_reveal_waits_for_the_practice_question_before_it():
    items = mark_reveals([_q("q1"), _p("p1"), _p("p2", kind="notice"), _p("p3", reveal=False)])
    assert items[1]["waits"] == "q1" and items[1]["after"] == "q1"
    assert items[2]["waits"] == "q1"
    assert "waits" not in items[3]


def test_an_answered_question_shows_its_reveal_at_once():
    items = mark_reveals([_q("q1", state='{"passed": false}'), _p("p1")])
    assert items[1]["waits"] == "" and items[1]["after"] == "q1"


def test_no_reveal_after_a_scored_question_or_with_no_question_before_it():
    items = mark_reveals([_p("p0"), _q("q1", required=True), _p("p1")])
    assert items[0]["after"] == "" and items[1 + 1]["after"] == ""
    assert not items[0]["waits"] and not items[2]["waits"]


def test_the_page_sends_a_waiting_reveal_hidden_and_names_its_question():
    t = strings("ar")
    waiting = render_to_string("courses/learner/text.html", {"block": {**_p("p1"), "after": "q1", "waits": "q1"}, "t": t})
    assert 'data-reveal="q1"' in waiting and " hidden>" in waiting
    shown = render_to_string("courses/learner/text.html", {"block": {**_p("p1"), "after": "q1", "waits": ""}, "t": t})
    assert 'data-reveal="q1"' in shown and "hidden" not in shown
    notice = render_to_string("courses/learner/notice.html", {"block": {**_p("n1", kind="notice"), "after": "q1", "waits": "q1"}, "t": t})
    assert 'data-reveal="q1"' in notice and " hidden>" in notice
    plain = render_to_string("courses/learner/text.html", {"block": _p("p2", reveal=False), "t": t})
    assert "data-reveal" not in plain


def _program(*blocks_):
    T, lesson, module, sources = (BASE[n] for n in ("T", "lesson", "module", "sources"))
    ref = ("A test reference", "ناشر تجريبي", "Test publisher", "https://example.org/reference", "روجع اليوم", "Reviewed today")
    return {"title": T("دورة", "Course"), "summary": T("ملخص", "Summary"), "goal": T("هدف", "Goal"), "audience": T("فئة", "People"),
            "purpose": "", "minutes": None, "pass_mark": None, "cover": "relay", "certificate": False,
            "modules": [module(T("وحدة", "Module"), lesson(T("درس", "Lesson"), *blocks_, sources(ref)))]}


def _question(required):
    T, option, question = (BASE[n] for n in ("T", "option", "question"))
    return question(T("ما الذي تفعله", "What do you do"), [
        option("أتحقق", "I check", "تحقق", "A check", correct=True), option("أرد", "I reply", "رد", "A reply")],
        attempts=None, required=required)


def _codes(found):
    return {f["code"] for f in found}


def test_the_lint_refuses_a_reveal_with_no_question_or_after_a_scored_one():
    text = BASE["text"]
    alone = lint.lint(_program(text("يظهر بعد الإجابة", "Shown after the answer", reveal=True)))
    assert "reveal_alone" in _codes(alone)
    scored = lint.lint(_program(_question(True), text("يظهر بعد الإجابة", "Shown after the answer", reveal=True)))
    assert "reveal_after_scored" in _codes(scored)
    fine = lint.lint(_program(_question(False), text("يظهر بعد الإجابة", "Shown after the answer", reveal=True)))
    assert not {"reveal_alone", "reveal_after_scored"} & _codes(fine)


def test_each_sentence_of_a_situation_is_its_own_line():
    """Without punctuation a sentence that ends and a line that wraps must look different: every line of a situation,
    a course goal or a summary becomes its own unit (the visual gate's finding C2)."""
    t = strings("en")
    block = {"id": "q1", "kind": "question", "data": {"situation": "A first line\nA second line\n\n<b>not markup</b>",
             "prompt": "What do you do", "mode": "single", "required": False, "attempts": None,
             "options": [{"key": "a", "text": "One"}, {"key": "b", "text": "Two"}]}}
    page = render_to_string("courses/learner/question.html", {"block": block, "t": t})
    assert page.count('<span class="ln">') == 3
    assert "&lt;b&gt;not markup&lt;/b&gt;" in page and "<b>" not in page
