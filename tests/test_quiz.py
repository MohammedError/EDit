"""Final quiz: eligibility, attempts, layouts, grading and certificate issue. All people are fictitious."""

import random

import pytest
from django.urls import reverse

from apps.certificates.models import Certificate
from apps.learning import content_loader, quiz
from apps.learning import progress as prog
from apps.learning.models import AttemptAllowance, QuizAttempt, QuizQuestion

from .conftest import make_user

pytestmark = pytest.mark.django_db


@pytest.fixture
def program(db):
    return content_loader.load_program(content_loader.CONTENT_ROOT / "general-awareness", publish=True)


@pytest.fixture
def learner(db):
    return make_user("quiz.taker@example.com", full_name="Quiz Taker", preferred_language="en")


@pytest.fixture
def finished(learner, program):
    for lesson in program.lessons():
        prog.record_check_answer(learner, lesson, 0)
    return learner


@pytest.fixture
def client_in(client, finished):
    client.force_login(finished)
    return client


def correct_post(attempt):
    """Build POST data that answers every question correctly."""
    data = {}
    for q, options in quiz.questions_for(attempt):
        if q.kind == QuizQuestion.Kind.ORDERING:
            for index, _label in options:
                data[f"q{q.pk}_{index}"] = str(index + 1)
        else:
            data[f"q{q.pk}"] = str(q.data_en["answer"])
    return data


def test_quiz_content_loaded_with_all_types(program):
    kinds = set(program.questions.values_list("kind", flat=True))
    assert kinds == {"choice", "scenario", "true_false", "ordering"}
    assert program.questions.count() == 12


def test_quiz_locked_until_lessons_complete(learner, program):
    st = quiz.status(learner, program)
    assert not st.lessons_complete and not st.can_start
    with pytest.raises(quiz.QuizUnavailable):
        quiz.start_attempt(learner, program)


def test_layout_is_frozen_and_ordering_never_presolved(finished, program):
    attempt = quiz.start_attempt(finished, program, rng=random.Random(3))
    assert quiz.start_attempt(finished, program) == attempt  # reopening returns the same attempt
    by_pk = {item["q"]: item["order"] for item in attempt.layout}
    for q in program.questions.all():
        order = by_pk[q.pk]
        assert sorted(order) == list(range(len(q.data_en["options"])))
        if q.kind == "ordering":
            assert order != sorted(order)
        if q.kind == "true_false":
            assert order == [0, 1]


def test_perfect_attempt_passes_and_issues_certificate(client_in, finished, program):
    response = client_in.post(reverse("learning:quiz_start", args=[program.slug]))
    attempt = QuizAttempt.objects.get(user=finished)
    assert response["Location"] == reverse("learning:quiz_attempt", args=[program.slug, attempt.number])

    response = client_in.post(reverse("learning:quiz_attempt", args=[program.slug, 1]), correct_post(attempt))
    assert response["Location"] == reverse("learning:quiz_result", args=[program.slug, 1])
    attempt.refresh_from_db()
    assert attempt.score == 100 and attempt.passed is True
    cert = Certificate.objects.get(user=finished, program=program)
    assert cert.is_valid and cert.score == 100 and cert.holder_name == "Quiz Taker"

    result = client_in.get(response["Location"])
    assert result.status_code == 200
    assert reverse("certificates:download", args=[cert.code]) in result.content.decode()


def test_failing_attempt_and_attempt_limit(client_in, finished, program):
    for n in range(1, program.max_attempts + 1):
        client_in.post(reverse("learning:quiz_start", args=[program.slug]))
        attempt = QuizAttempt.objects.get(user=finished, number=n)
        data = correct_post(attempt)
        wrong = [q for q, _o in quiz.questions_for(attempt) if q.kind != "ordering"][:4]
        for q in wrong:  # 4 wrong of 12 -> 67%, below 80%
            data[f"q{q.pk}"] = str((q.data_en["answer"] + 1) % len(q.data_en["options"]))
        client_in.post(reverse("learning:quiz_attempt", args=[program.slug, n]), data)
        attempt.refresh_from_db()
        assert attempt.score == 67 and attempt.passed is False

    st = quiz.status(finished, program)
    assert st.remaining == 0 and not st.can_start
    response = client_in.post(reverse("learning:quiz_start", args=[program.slug]))
    assert response["Location"] == reverse("learning:quiz", args=[program.slug])
    assert QuizAttempt.objects.filter(user=finished).count() == program.max_attempts
    assert not Certificate.objects.exists()

    admin = make_user("grant.admin@example.com")
    AttemptAllowance.objects.create(user=finished, program=program, extra=1, granted_by=admin, note="Reviewed")
    assert quiz.status(finished, program).can_start


def test_missing_answers_are_flagged_and_nothing_is_saved(client_in, finished, program):
    client_in.post(reverse("learning:quiz_start", args=[program.slug]))
    attempt = QuizAttempt.objects.get(user=finished)
    data = correct_post(attempt)
    first_choice = next(q for q, _o in quiz.questions_for(attempt) if q.kind != "ordering")
    data.pop(f"q{first_choice.pk}")
    response = client_in.post(reverse("learning:quiz_attempt", args=[program.slug, 1]), data)
    assert response.status_code == 200
    assert 'quiz-q--missing' in response.content.decode()
    attempt.refresh_from_db()
    assert attempt.is_open


def test_ordering_requires_distinct_positions(client_in, finished, program):
    client_in.post(reverse("learning:quiz_start", args=[program.slug]))
    attempt = QuizAttempt.objects.get(user=finished)
    data = correct_post(attempt)
    q = next(q for q, _o in quiz.questions_for(attempt) if q.kind == "ordering")
    for key in [k for k in data if k.startswith(f"q{q.pk}_")]:
        data[key] = "1"
    _answers, missing = quiz.parse_answers(attempt, data)
    assert missing == [q.pk]


def test_wrong_order_is_incorrect(finished, program):
    q = program.questions.filter(kind="ordering").first()
    assert quiz.is_correct(q, [0, 1, 2, 3]) is True
    assert quiz.is_correct(q, [1, 0, 2, 3]) is False


def test_submitted_attempt_cannot_be_resubmitted(client_in, finished, program):
    client_in.post(reverse("learning:quiz_start", args=[program.slug]))
    attempt = QuizAttempt.objects.get(user=finished)
    url = reverse("learning:quiz_attempt", args=[program.slug, 1])
    data = correct_post(attempt)
    client_in.post(url, data)
    again = client_in.post(url, {})
    assert again["Location"] == reverse("learning:quiz_result", args=[program.slug, 1])
    assert Certificate.objects.count() == 1


def test_other_users_attempts_are_not_reachable(client, finished, program):
    attempt = quiz.start_attempt(finished, program)
    intruder = make_user("intruder@example.com")
    client.force_login(intruder)
    assert client.get(reverse("learning:quiz_attempt", args=[program.slug, attempt.number])).status_code == 404


def test_quiz_pages_render_in_arabic(client, program):
    user = make_user("arabic.quiz@example.com", preferred_language="ar")
    for lesson in program.lessons():
        prog.record_check_answer(user, lesson, 0)
    client.force_login(user)
    client.post(reverse("learning:quiz_start", args=[program.slug]))
    page = client.get(reverse("learning:quiz_attempt", args=[program.slug, 1]), HTTP_ACCEPT_LANGUAGE="ar")
    html = page.content.decode()
    assert page.status_code == 200 and 'dir="rtl"' in html
    assert program.questions.first().data_ar["prompt"][:20] in html
    assert "{{report_contact}}" not in html


def test_settings_change_does_not_affect_open_attempt(finished, program):
    attempt = quiz.start_attempt(finished, program)
    program.pass_mark = 100
    program.save()
    attempt.refresh_from_db()
    assert attempt.pass_mark == 80


def test_quiz_validator_rejects_bad_questions():
    good = {
        "key": "k", "kind": "choice",
        "ar": {"prompt": "س", "options": ["أ", "ب"], "answer": 0, "explain": "ش"},
        "en": {"prompt": "Q", "options": ["A", "B"], "answer": 0, "explain": "E"},
    }
    assert content_loader.validate_question(good, "x", set()) == []
    bad = {**good, "en": {**good["en"], "answer": 1}}
    assert content_loader.validate_question(bad, "x", set())
    tf = {**good, "kind": "true_false", "ar": {**good["ar"], "options": ["أ", "ب", "ج"]}}
    assert content_loader.validate_question(tf, "x", set())
    order = {**good, "kind": "ordering"}
    assert content_loader.validate_question(order, "x", set())  # needs 3-6 steps
