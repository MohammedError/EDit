from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.translation import gettext as _
from django.views.decorators.http import require_POST

from . import progress as prog
from .models import Lesson


def _visible_program(request, slug):
    from .models import Program

    qs = Program.objects.all()
    if not request.user.has_perm("learning.view_program"):
        qs = qs.filter(is_published=True)
    return get_object_or_404(qs, slug=slug)


def employee_home(request):
    done = prog.completed_lesson_ids(request.user)
    items = [prog.program_progress(request.user, p, done) for p in prog.published_programs()]
    in_progress = next((i for i in items if i.started and not i.lessons_complete), None)
    return render(request, "learning/home.html", {"items": items, "focus": in_progress or (items[0] if items else None)})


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
        {"program": program, "modules": modules, "done_ids": done, "p": prog.program_progress(request.user, program, done)},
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


@login_required
def my_progress(request):
    done = prog.completed_lesson_ids(request.user)
    items = [prog.program_progress(request.user, p, done) for p in prog.published_programs()]
    return render(request, "learning/progress.html", {"items": items})


@login_required
def account_settings(request):
    employee = getattr(request.user, "employee", None)
    return render(request, "learning/settings.html", {"employee": employee})
