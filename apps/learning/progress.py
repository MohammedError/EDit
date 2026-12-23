from dataclasses import dataclass

from django.db import transaction
from django.utils import timezone

from .models import Lesson, LessonProgress, Program


@dataclass
class ProgramProgress:
    program: Program
    total: int
    done: int
    next_lesson: Lesson | None

    @property
    def percent(self):
        return round(100 * self.done / self.total) if self.total else 0

    @property
    def started(self):
        return self.done > 0

    @property
    def lessons_complete(self):
        return self.total > 0 and self.done == self.total


def completed_lesson_ids(user):
    return set(
        LessonProgress.objects.filter(user=user, completed_at__isnull=False).values_list("lesson_id", flat=True)
    )


def program_progress(user, program, done_ids=None):
    done_ids = completed_lesson_ids(user) if done_ids is None else done_ids
    lessons = list(program.lessons().select_related("module"))
    next_lesson = next((lesson for lesson in lessons if lesson.pk not in done_ids), None)
    return ProgramProgress(program, len(lessons), sum(1 for x in lessons if x.pk in done_ids), next_lesson)


def published_programs():
    return Program.objects.filter(is_published=True)


@transaction.atomic
def record_check_answer(user, lesson, choice):
    """Store the answer to a lesson's check question. Answering (right or wrong) completes the lesson."""
    content = lesson.content
    correct = choice == content["check"]["answer"]
    progress, _ = LessonProgress.objects.select_for_update().get_or_create(user=user, lesson=lesson)
    progress.check_attempts += 1
    progress.check_correct = correct
    if progress.completed_at is None:
        progress.completed_at = timezone.now()
    progress.save()
    return correct


def mark_started(user, lesson):
    LessonProgress.objects.get_or_create(user=user, lesson=lesson)


def neighbours(lesson):
    lessons = list(lesson.module.program.lessons().only("pk", "slug", "title_ar", "title_en"))
    index = next(i for i, x in enumerate(lessons) if x.pk == lesson.pk)
    previous = lessons[index - 1] if index > 0 else None
    following = lessons[index + 1] if index + 1 < len(lessons) else None
    return previous, following, index + 1, len(lessons)
