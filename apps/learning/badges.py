"""Gentle, private recognition. No points, no leaderboards: badges are only ever shown to their owner."""

from dataclasses import dataclass

from django.utils.translation import gettext_lazy as _


@dataclass
class Badge:
    key: str
    title: str
    description: str
    earned: bool
    symbol: str


def badges_for(user, program, done_ids, quiz_status=None, certificate=None):
    lessons = list(program.lessons().select_related("module"))
    by_module = {}
    for lesson in lessons:
        by_module.setdefault(lesson.module, []).append(lesson)
    out = [
        Badge("first-step", _("First step"), _("Finished your first lesson."),
              any(lesson.pk in done_ids for lesson in lessons), "1"),
    ]
    for module, items in by_module.items():
        out.append(Badge(
            f"module-{module.key}", module.title, _("Finished every lesson in this module."),
            all(lesson.pk in done_ids for lesson in items), "✓",
        ))
    passed = bool(quiz_status and quiz_status.passed)
    out.append(Badge("quiz", _("Quiz passed"), _("Passed the final quiz."), passed, "★"))
    perfect = bool(quiz_status and quiz_status.passed_attempt and quiz_status.passed_attempt.score == 100)
    out.append(Badge("perfect", _("Full marks"), _("Answered every quiz question correctly."), perfect, "◆"))
    out.append(Badge("certified", _("Certified"), _("Earned the program certificate."), certificate is not None, "✦"))
    return out
