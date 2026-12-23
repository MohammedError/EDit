from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.translation import gettext as _
from django.views.decorators.http import require_POST

from apps.core import audit

from . import progress as prog
from . import quiz
from .models import Lesson, QuizAttempt


def _visible_program(request, slug):
    from .models import Program

    qs = Program.objects.all()
    if not request.user.has_perm("learning.view_program"):
        qs = qs.filter(is_published=True)
    return get_object_or_404(qs, slug=slug)


def employee_home(request):
    done = prog.completed_lesson_ids(request.user)
    items = []
    for program in prog.published_programs():
        item = prog.program_progress(request.user, program, done)
        item.certificate = _valid_certificate(request.user, program)
        item.quiz = quiz.status(request.user, program) if item.lessons_complete and not item.certificate else None
        items.append(item)
    # Next step, in order of urgency: a lesson in progress, a quiz waiting, then a program not yet started.
    focus = (
        next((i for i in items if i.started and not i.lessons_complete), None)
        or next((i for i in items if i.quiz and i.quiz.can_start), None)
        or next((i for i in items if not i.started), None)
    )
    return render(request, "learning/home.html", {"items": items, "focus": focus})


@login_required
def program_detail(request, slug):
    program = _visible_program(request, slug)
    done = prog.completed_lesson_ids(request.user)
    modules = []
    for module in program.modules.prefetch_related("lessons"):
        lessons = list(module.lessons.all())
        modules.append({"module": module, "lessons": lessons, "done": sum(1 for x in lessons if x.pk in done)})
    return render(
        request, "learning/program.html",
        {
            "program": program, "modules": modules, "done_ids": done,
            "p": prog.program_progress(request.user, program, done),
            "st": quiz.status(request.user, program), "certificate": _valid_certificate(request.user, program),
        },
    )


@login_required
def lesson_detail(request, slug, lesson_slug):
    program = _visible_program(request, slug)
    lesson = get_object_or_404(Lesson.objects.select_related("module__program"), module__program=program, slug=lesson_slug)
    prog.mark_started(request.user, lesson)
    previous, following, position, total = prog.neighbours(lesson)
    answered = request.session.get(f"lesson_answer_{lesson.pk}")
    content = lesson.content
    return render(
        request, "learning/lesson.html",
        {
            "program": program, "lesson": lesson, "c": content,
            "previous": previous, "next": following, "position": position, "total": total,
            "answered": answered,
            "correct": answered is not None and answered == content["check"]["answer"],
        },
    )


@login_required
@require_POST
def lesson_answer(request, slug, lesson_slug):
    program = _visible_program(request, slug)
    lesson = get_object_or_404(Lesson, module__program=program, slug=lesson_slug)
    target = reverse("learning:lesson", args=[program.slug, lesson.slug]) + "#check"
    try:
        choice = int(request.POST.get("choice", ""))
    except ValueError:
        choice = -1
    if not 0 <= choice < len(lesson.content["check"]["options"]):
        messages.error(request, _("Please choose an answer."))
    else:
        prog.record_check_answer(request.user, lesson, choice)
        request.session[f"lesson_answer_{lesson.pk}"] = choice
    return redirect(target)


@login_required
@require_POST
def lesson_retry(request, slug, lesson_slug):
    program = _visible_program(request, slug)
    lesson = get_object_or_404(Lesson, module__program=program, slug=lesson_slug)
    request.session.pop(f"lesson_answer_{lesson.pk}", None)
    return redirect(reverse("learning:lesson", args=[program.slug, lesson.slug]) + "#check")


def _valid_certificate(user, program):
    from apps.certificates.models import Certificate

    return Certificate.objects.filter(user=user, program=program, status=Certificate.Status.VALID).first()


@login_required
def my_progress(request):
    from .badges import badges_for

    done = prog.completed_lesson_ids(request.user)
    items = []
    for program in prog.published_programs():
        st = quiz.status(request.user, program)
        cert = _valid_certificate(request.user, program)
        items.append({
            "p": prog.program_progress(request.user, program, done), "quiz": st, "certificate": cert,
            "badges": badges_for(request.user, program, done, st, cert),
        })
    return render(request, "learning/progress.html", {"items": items})


# --- Final quiz ----------------------------------------------------------------------------------

@login_required
def quiz_intro(request, slug):
    program = _visible_program(request, slug)
    return render(request, "learning/quiz_intro.html", {
        "program": program, "st": quiz.status(request.user, program),
        "count": program.questions.filter(is_active=True).count(),
        "certificate": _valid_certificate(request.user, program),
    })


@login_required
@require_POST
def quiz_start(request, slug):
    program = _visible_program(request, slug)
    try:
        attempt = quiz.start_attempt(request.user, program)
    except quiz.QuizUnavailable:
        messages.error(request, _("The quiz isn't available to you right now."))
        return redirect("learning:quiz", slug=program.slug)
    audit.record("quiz.started", request=request, target=attempt)
    return redirect("learning:quiz_attempt", slug=program.slug, number=attempt.number)


@login_required
def quiz_attempt(request, slug, number):
    program = _visible_program(request, slug)
    attempt = get_object_or_404(QuizAttempt, user=request.user, program=program, number=number)
    if not attempt.is_open:
        return redirect("learning:quiz_result", slug=program.slug, number=attempt.number)
    questions = quiz.questions_for(attempt)
    answers, missing = {}, []
    if request.method == "POST":
        answers, missing = quiz.parse_answers(attempt, request.POST)
        if not missing:
            attempt, submitted = quiz.submit(attempt, answers)
            if submitted:
                audit.record("quiz.submitted", request=request, target=attempt,
                             details={"score": attempt.score, "passed": attempt.passed})
                if attempt.passed:
                    from apps.certificates.services import issue_for_attempt

                    issue_for_attempt(attempt)
            return redirect("learning:quiz_result", slug=program.slug, number=attempt.number)
        messages.error(request, _("Please answer every question. The unanswered ones are marked."))
    posted = request.POST if request.method == "POST" else {}
    items = []
    for q, options in questions:
        rows = []
        for index, label in options:
            if q.kind == q.Kind.ORDERING:
                name = f"q{q.pk}_{index}"
                rows.append({"index": index, "label": label, "name": name, "value": posted.get(name, "")})
            else:
                name = f"q{q.pk}"
                rows.append({"index": index, "label": label, "name": name, "checked": posted.get(name) == str(index)})
        items.append({"q": q, "options": rows, "missing": q.pk in missing, "positions": range(1, len(rows) + 1)})
    return render(request, "learning/quiz_attempt.html", {"program": program, "attempt": attempt, "items": items})


@login_required
def quiz_result(request, slug, number):
    program = _visible_program(request, slug)
    attempt = get_object_or_404(QuizAttempt, user=request.user, program=program, number=number)
    if attempt.is_open:
        return redirect("learning:quiz_attempt", slug=program.slug, number=attempt.number)
    review = []
    for q, options in quiz.questions_for(attempt):
        answer = attempt.answers.get(str(q.pk))
        labels = dict(options)
        if q.kind == q.Kind.ORDERING:
            yours = [labels.get(i, "") for i in (answer or [])]
            correct = q.data["options"]
        else:
            yours = [labels.get(answer, "")] if answer is not None else []
            correct = [q.data["options"][q.data["answer"]]]
        review.append({"q": q, "ok": attempt.results.get(str(q.pk), False), "yours": yours, "correct": correct})
    return render(request, "learning/quiz_result.html", {
        "program": program, "attempt": attempt, "review": review,
        "st": quiz.status(request.user, program), "certificate": _valid_certificate(request.user, program),
    })


@login_required
def account_settings(request):
    employee = getattr(request.user, "employee", None)
    return render(request, "learning/settings.html", {"employee": employee})
