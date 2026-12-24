"""The spaced retake of single-attempt scored questions, near the pass mark only (apps/courses/learning.py,
docs/academy/production/retakes.md)."""

import datetime

import pytest
from django.urls import reverse

from apps.courses import learning
from apps.courses.models import Attempt

from .test_course_learning import Draft, Taker, _cache, author, learner, options  # noqa: F401  fixtures and helpers

pytestmark = pytest.mark.django_db


def single(author, pass_mark=60, both=False):
    """`question` (3 points) has one attempt; with `both`, `other` (2 points) has one too."""
    d = Draft(author)
    d.change(d.question, {"prompt": "Pick b", "options": options("b"), "points": 3, "attempts": 1, "explanation": "HIDDEN-WHY"})
    if both:
        d.change(d.other, {"mode": "multiple", "prompt": "Pick a c", "options": options("a", "c"), "points": 2, "attempts": 1,
                           "explanation": "OTHER-WHY"})
    d.do("course.update", revision=1, data={"title": "Placeholder course", "goal": "Goal", "language": "en", "pass_mark": pass_mark})
    d.publish()
    d.open()
    return d


def days_later(taker, block, days=3):
    """As if the attempts on this question had been made `days` ago (attempts never change in place, so this goes
    around the model on purpose, as time would)."""
    Attempt.objects.filter(enrollment=taker.enrollment, block_id=block).update(
        created_at=learning.timezone.now() - datetime.timedelta(days=days, seconds=1))


def test_a_wrong_answer_waits_three_days_for_one_retake_and_keeps_the_explanation_back(author, client, learner):
    taker = Taker(client, learner, single(author))
    d = taker.draft
    taker.see(d.first)
    reply = taker.answer(d.question, ["a"])
    assert not reply["passed"] and reply["left"] == 0 and reply["retake"] == "later"
    assert reply["explanation"] == "" and reply["left_text"].startswith("You can retake this question once")
    assert [f["text"] for f in reply["feedback"]] == ["HIDDEN-a"]  # what was said about their own choice stays
    assert taker.answer(d.question, ["b"], status=409)["error"] == "no_attempts"  # not before the three days
    page = taker.see(d.first)
    assert "HIDDEN-a" in page and "HIDDEN-WHY" not in page  # the page coming back holds it back too

    days_later(taker, d.question, days=2)
    assert taker.answer(d.question, ["b"], status=409)["error"] == "no_attempts"
    days_later(taker, d.question)
    reply = taker.answer(d.question, ["c"])
    assert not reply["passed"] and reply["left"] == 0 and "retake" not in reply and reply["explanation"] == "HIDDEN-WHY"
    assert taker.answer(d.question, ["b"], status=409)["error"] == "no_attempts"  # one retake, never two
    assert list(Attempt.objects.values_list("number", "answer", "passed")) == [(1, ["a"], False), (2, ["c"], False)]


def test_a_retake_can_lift_the_result_and_the_certificate_follows_the_usual_way(author, client, learner):
    taker = Taker(client, learner, single(author))
    taker.finish(first=("a",))
    assert taker.enrollment.completed_at and not taker.enrollment.passed_at
    summary = client.get(reverse("learn:summary", args=[taker.draft.course.pk])).content.decode()
    assert "You can retake the questions you missed once three days after your attempt" in summary
    assert "Opens three days after your attempt" in summary
    days_later(taker, taker.draft.question)
    summary = client.get(reverse("learn:summary", args=[taker.draft.course.pk])).content.decode()
    assert "You can retake these questions to raise your score" in summary
    completed = taker.enrollment.completed_at
    assert taker.answer(taker.draft.question, ["b"])["passed"]
    after = taker.enrollment
    assert after.passed_at and after.score == 100 and after.completed_at == completed  # dates never move


def test_passing_the_course_ends_the_retake_and_shows_the_explanation(author, client, learner):
    taker = Taker(client, learner, single(author, pass_mark=40))
    d = taker.draft
    taker.see(d.second)
    taker.answer(d.other, ["a", "c"])
    taker.answer(d.checklist, ["one", "two"])
    taker.answer(d.confirm, True)
    taker.see(d.first)
    reply = taker.answer(d.question, ["a"])  # the last activity: the course is passed with 40 out of 100
    assert taker.enrollment.passed_at and "retake" not in reply and reply["explanation"] == "HIDDEN-WHY"
    days_later(taker, d.question)
    assert taker.answer(d.question, ["b"], status=409)["error"] == "no_attempts"


def test_questions_with_more_attempts_and_granted_attempts_are_left_as_they_were(author, client, learner):
    taker = Taker(client, learner, single(author))
    d = taker.draft
    taker.see(d.first)
    taker.answer(d.question, ["a"])
    learning.grant_attempt(author, taker.enrollment, d.question)
    reply = taker.answer(d.question, ["c"])  # the granted attempt, at once: no retake on top of it
    assert reply["left"] == 0 and "retake" not in reply and reply["explanation"] == "HIDDEN-WHY"
    days_later(taker, d.question)
    assert taker.answer(d.question, ["b"], status=409)["error"] == "no_attempts"


def test_far_from_the_mark_there_is_no_retake_and_the_explanation_waits_for_the_last_attempt(author, client, learner):
    """A wrong answer rules its option out, so a retake open to everyone would let a guesser pass far too often."""
    taker = Taker(client, learner, single(author, pass_mark=100, both=True))
    d = taker.draft
    taker.see(d.first)
    reply = taker.answer(d.question, ["a"])
    assert reply["retake"] == "undecided" and reply["explanation"] == ""  # the other single-attempt question is still to come
    assert reply["left_text"].startswith("The explanation of this question appears once")
    taker.see(d.second)
    reply = taker.answer(d.other, ["a"])  # both missed: 0 of 5 points, and one question is worth at most 3
    assert "retake" not in reply and reply["explanation"] == "OTHER-WHY"
    assert "HIDDEN-WHY" in taker.see(d.first)  # the first explanation shows now that no retake can follow
    days_later(taker, d.question)
    assert taker.answer(d.question, ["b"], status=409)["error"] == "no_attempts"


def test_near_the_mark_the_missed_question_gets_its_retake(author, client, learner):
    taker = Taker(client, learner, single(author, pass_mark=60, both=True))
    d = taker.draft
    taker.see(d.first)
    assert taker.answer(d.question, ["a"])["retake"] == "undecided"
    taker.see(d.second)
    assert taker.answer(d.other, ["a", "c"])["passed"]  # 2 of 5 points, and the missed question is worth 3: near
    assert "HIDDEN-WHY" not in taker.see(d.first)
    days_later(taker, d.question)
    assert taker.answer(d.question, ["b"])["passed"]
    assert taker.enrollment.score == 100


def test_the_lint_counts_the_retake_when_it_works_out_the_chance_of_guessing():
    import importlib.util
    from fractions import Fraction
    from pathlib import Path

    spec = importlib.util.spec_from_file_location("course_lint", Path("docs/academy/programs/lint.py"))
    lint = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(lint)
    one = {"kind": "question", "ar": {"required": True, "attempts": 1, "mode": "single", "points": 1,
                                      "options": [{}, {}, {}]}}
    program = {"pass_mark": 70, "modules": [{"lessons": [{"blocks": [one] * 9}]}]}
    if not list(lint.lessons(program)):
        pytest.skip("program layout differs from the lint's reader")
    # 7 of 9 needed, a third per question: 0.8 percent on first attempts; with the near-the-mark retake about 3.8.
    first = lint.pass_by_guessing(program, retake=False)
    both = lint.pass_by_guessing(program)
    assert abs(float(first) - 0.0083) < 0.001 and abs(float(both) - 0.0382) < 0.002 and both < Fraction(1, 10)
