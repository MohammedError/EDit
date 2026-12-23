"""Final quiz: eligibility, attempts, frozen layouts and grading."""

import random
from dataclasses import dataclass

from django.db import IntegrityError, transaction
from django.db.models import Max, Sum
from django.utils import timezone

from .models import AttemptAllowance, QuizAttempt, QuizQuestion
from .progress import program_progress

Kind = QuizQuestion.Kind


@dataclass
class QuizStatus:
    lessons_complete: bool
    has_questions: bool
    allowed: int
    used: int
    open_attempt: QuizAttempt | None
    best: QuizAttempt | None
    passed_attempt: QuizAttempt | None

    @property
    def remaining(self):
        return max(self.allowed - self.used, 0)

    @property
    def passed(self):
        return self.passed_attempt is not None

    @property
    def can_start(self):
        return (
            self.lessons_complete and self.has_questions and not self.passed
            and (self.open_attempt is not None or self.remaining > 0)
        )


def allowed_attempts(user, program):
    extra = AttemptAllowance.objects.filter(user=user, program=program).aggregate(n=Sum("extra"))["n"] or 0
    return program.max_attempts + extra


def status(user, program):
    attempts = list(QuizAttempt.objects.filter(user=user, program=program))
    submitted = [a for a in attempts if not a.is_open]
    return QuizStatus(
        lessons_complete=program_progress(user, program).lessons_complete,
        has_questions=program.questions.filter(is_active=True).exists(),
        allowed=allowed_attempts(user, program),
        used=len(attempts),  # an attempt counts once it has been started
        open_attempt=next((a for a in attempts if a.is_open), None),
        best=max(submitted, key=lambda a: (a.score or 0, -a.number), default=None),
        passed_attempt=next((a for a in sorted(submitted, key=lambda a: a.number) if a.passed), None),
    )


def _layout(questions, rng):
    questions = list(questions)
    rng.shuffle(questions)
    layout = []
    for q in questions:
        n = len(q.data_en["options"])
        order = list(range(n))
        if q.kind != Kind.TRUE_FALSE:  # keep "True / False" in a natural order
            rng.shuffle(order)
            if q.kind == Kind.ORDERING and n > 1 and order == sorted(order):
                order = order[1:] + order[:1]  # never show an ordering question already solved
        layout.append({"q": q.pk, "order": order})
    return layout


class QuizUnavailable(Exception):
    pass


def start_attempt(user, program, rng=None):
    """Return the open attempt, or create the next one if the learner may start."""
    rng = rng or random.SystemRandom()
    for _ in range(3):
        with transaction.atomic():
            st = status(user, program)
            if st.open_attempt:
                return st.open_attempt
            if not st.can_start:
                raise QuizUnavailable
            number = (QuizAttempt.objects.filter(user=user, program=program).aggregate(n=Max("number"))["n"] or 0) + 1
            try:
                with transaction.atomic():
                    return QuizAttempt.objects.create(
                        user=user, program=program, number=number, pass_mark=program.pass_mark,
                        layout=_layout(program.questions.filter(is_active=True), rng),
                    )
            except IntegrityError:
                continue  # a parallel request created it first; re-read
    raise QuizUnavailable


def questions_for(attempt):
    """[(question, [(original_index, label), ...]), ...] in the attempt's frozen display order."""
    by_pk = QuizQuestion.objects.in_bulk([item["q"] for item in attempt.layout])
    out = []
    for item in attempt.layout:
        q = by_pk.get(item["q"])
        if q is None:
            continue
        options = q.data["options"]
        out.append((q, [(i, options[i]) for i in item["order"] if i < len(options)]))
    return out


def parse_answers(attempt, post):
    """Read answers from POST data. Returns (answers, missing_question_pks)."""
    answers, missing = {}, []
    for q, options in questions_for(attempt):
        valid = {i for i, _label in options}
        if q.kind == Kind.ORDERING:
            positions = {}
            for i in valid:
                try:
                    positions[i] = int(post.get(f"q{q.pk}_{i}", ""))
                except ValueError:
                    positions[i] = None
            ranks = list(positions.values())
            if None in ranks or sorted(ranks) != list(range(1, len(valid) + 1)):
                missing.append(q.pk)
                continue
            answers[str(q.pk)] = [i for i, _rank in sorted(positions.items(), key=lambda kv: kv[1])]
        else:
            try:
                choice = int(post.get(f"q{q.pk}", ""))
            except ValueError:
                choice = None
            if choice not in valid:
                missing.append(q.pk)
                continue
            answers[str(q.pk)] = choice
    return answers, missing


def is_correct(question, answer):
    if question.kind == Kind.ORDERING:
        return answer == list(range(len(question.data_en["options"])))
    return answer == question.data_en["answer"]


@transaction.atomic
def submit(attempt, answers):
    attempt = QuizAttempt.objects.select_for_update().get(pk=attempt.pk)
    if not attempt.is_open:
        return attempt, False
    questions = questions_for(attempt)
    results = {str(q.pk): is_correct(q, answers.get(str(q.pk))) for q, _options in questions}
    correct = sum(results.values())
    attempt.answers = answers
    attempt.results = results
    attempt.score = round(100 * correct / len(results)) if results else 0
    attempt.passed = attempt.score >= attempt.pass_mark
    attempt.submitted_at = timezone.now()
    attempt.save()
    return attempt, True
