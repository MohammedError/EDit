"""The spaced retake of a single-attempt scored question (apps/courses/learning.py, docs/academy/production/retakes.md)."""

import datetime

import pytest
from django.urls import reverse

from apps.courses import learning
from apps.courses.models import Attempt

from .test_course_learning import Draft, Taker, _cache, author, learner, options  # noqa: F401  fixtures and helpers

pytestmark = pytest.mark.django_db


def single(author, pass_mark=60):
    d = Draft(author)
    d.change(d.question, {"prompt": "Pick b", "options": options("b"), "points": 3, "attempts": 1, "explanation": "HIDDEN-WHY"})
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
