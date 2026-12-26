# Author the designed experiences of the rewritten courses (v3) on their draft lessons, through the Creation Center's
# own operations, as the user named by EXPERIENCE_USER. Run in `manage.py shell`. Idempotent: it sets the parts of the
# kept types it authors (the card on Security lessons 1 to 7, the channel maps the owner approved in v2 on the questions
# v3 kept word for word, the improving draft on Marketing's practice drafts); the operations carry retired parts along. An experience published on a
# lesson that no published version holds yet shows nothing to anyone until the owner publishes the course.
import os
import re

from apps.accounts.models import User
from apps.courses import experiences, services
from apps.courses.models import Block, Course, Lesson, LessonExperience

user = User.objects.get(email__iexact=os.environ["EXPERIENCE_USER"])
done = []


def published_course(title):
    """The one live course of this title that has been published, found the way build.py finds it."""
    found = [c for c in Course.objects.filter(title=title, archived_at=None) if c.versions.exists()]
    if len(found) != 1:
        raise SystemExit(f"{title}: expected one published course, found {len(found)}")
    return found[0]


def lessons_of(course):
    found = []
    for module in course.modules.filter(deleted_at=None).order_by("position"):
        found += list(module.lessons.filter(deleted_at=None).order_by("position"))
    return found


def blocks_of(lesson):
    return list(lesson.blocks.filter(deleted_at=None).order_by("position"))


def put(course, lesson, parts):
    """Save these parts as the lesson's experience and publish it, refusing anything the checker reports."""
    services.apply(user, course.pk, "experience.save", {"lesson": str(lesson.pk), "parts": parts})
    row = LessonExperience.objects.get(lesson_id=str(lesson.pk))
    state = services.state(course, user)["experiences"][str(lesson.pk)]
    if state["problems"]:
        raise SystemExit(f"{course.title} {lesson.title}: {state['problems']}")
    services.apply(user, course.pk, "experience.publish", {"lesson": str(lesson.pk)})
    row.refresh_from_db()
    done.append((course.title, lesson.title, [p["type"] for p in experiences.parts_of(row.config)]))


def options_of(block):
    return {o["key"]: o["text"].strip() for o in block.data.get("options", [])}


def carried_channels(course, live_lessons):
    """Channel maps from the course's earlier lessons whose question survives unchanged (same situation, same answers
    under the same keys) in the current draft: the routes and the real channel's name were approved with those words."""
    live = {}
    for lesson in live_lessons:
        for block in blocks_of(lesson):
            if block.kind == "question" and block.data.get("situation"):
                live[(block.data["situation"].strip(), tuple(sorted(options_of(block).items())))] = block
    found = {}
    old_lessons = Lesson.objects.filter(module__course=course).exclude(pk__in=[x.pk for x in live_lessons])
    for row in LessonExperience.objects.filter(lesson_id__in=[str(x.pk) for x in old_lessons]):
        for part in experiences.parts_of(row.config):
            if part.get("type") != "channel":
                continue
            old = Block.objects.filter(pk=part.get("block")).first()
            if old is None:
                continue
            match = live.get(((old.data.get("situation") or "").strip(), tuple(sorted(options_of(old).items()))))
            if match is not None:
                found[match.pk] = {"type": "channel", "block": str(match.pk), "routes": part["routes"], "real": part["real"]}
    return found


# Security Awareness: the pause and check card grows lesson by lesson (each of lessons 1 to 7 ends on one rule notice),
# and the channel maps carried from v2 sit with their questions, in the order the blocks are read.
security = published_course("الوعي الأمني")
security_lessons = lessons_of(security)
channels = carried_channels(security, security_lessons)
earlier = []
for at, lesson in enumerate(security_lessons):
    blocks = blocks_of(lesson)
    parts = [(b.position, channels[b.pk]) for b in blocks if b.pk in channels]
    if at < 7:
        notices = [b for b in blocks if b.kind == "notice"]
        if not notices:
            raise SystemExit(f"Security {lesson.title}: no rule notice")
        rule = notices[-1]
        parts.append((rule.position, {"type": "card", "block": str(rule.pk), "earlier": [str(k) for k in earlier]}))
        earlier.append(rule.pk)
    if parts:
        put(security, lesson, [part for _, part in sorted(parts, key=lambda x: x[0])])
print("PREPARED channel maps carried from v2", len(channels))

# Marketing Basics: every practice draft improves when the right wording is chosen (the scored drafts are left alone).
marketing = published_course("أساسيات التسويق")
for lesson in lessons_of(marketing):
    drafts = [b for b in blocks_of(lesson) if b.kind == "question" and b.data.get("required") is False
              and b.data.get("mode") != "multiple" and re.match(r"^مسودة", b.data.get("situation") or "")]
    if drafts:
        put(marketing, lesson, [{"type": "rewrite", "block": str(b.pk), "line": 0} for b in drafts])

for title, lesson, types in done:
    print("PREPARED", title, "|", lesson, "|", types)
print("PREPARED count", len(done))
