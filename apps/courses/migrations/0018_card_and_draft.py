from django.db import migrations
from django.utils import timezone

# Two experiences the courses' own designs call for (docs/academy/experience/lessons.md), by the keys of draft lessons
# and blocks, which every version published from that draft keeps:
# - Security Awareness is built on one card, pause and check: each of its first seven lessons closes with a notice whose
#   last paragraph is that lesson's rule (docs/academy/production/security-awareness-v2/design.md, section 1). Each of
#   these lessons gets the card: its own rule joining the rules of the lessons before it.
# - In Marketing Basics every activity judges a draft or chooses between wordings (its design, section 1). Three practice
#   questions have a draft on the first line of their situation and rewordings as options: once the right wording is
#   chosen, the draft is shown struck and that wording in its place.
# Each part is attached only where the published lesson has exactly what it needs. Anywhere else (a local copy, the
# tests) nothing happens. Configuration only: lessons, versions and learner records are untouched.

SECURITY = [
    "1b1386ee-2955-446f-b0bc-0a5eb988f411",
    "a80b07d6-256c-4f73-99da-57be6f305433",
    "10fe2c86-913c-4c16-ba1d-0832d1f6a508",
    "284a2fb6-3398-460d-86da-5fcee2d4c6f3",
    "5b0823c5-541b-4105-9ca0-79ae173f8290",
    "c13f3eb5-95ed-42db-a4b9-2c4c796e61a9",
    "121abd29-70af-4bb8-b3a8-f36b49709b2f",
]
REWRITES = {  # lesson: question with a draft on line 0
    "00c2e665-953c-4982-9ab5-d6335a24fcf9": "7ea20900-6bc6-4f1a-98d6-5779c4b9d2ac",
    "b81b165d-deb2-4f6b-8213-d57ea06bae2a": "fb8ef8ed-cb73-4159-984f-64d186eeb11a",
    "94ddf6e0-27cd-47de-9356-6bb76e97cc0b": "3d96734a-9744-4361-a8ad-a97890d0d916",
}
NOTE = "Card and draft experiences (docs/academy/experience/lessons.md)"


def latest_lessons(CourseVersion):
    found = {}
    for version in CourseVersion.objects.order_by("published_at", "pk"):  # newer versions overwrite older ones
        for module in version.snapshot.get("modules", []):
            for lesson in module.get("lessons", []):
                found[lesson.get("id")] = lesson.get("blocks", [])
    return found


def rule_notice(blocks):
    """The notice that closes a lesson of the card, if it is one: the last notice, saying which rule it is."""
    notices = [b for b in blocks if b.get("kind") == "notice"]
    if not notices:
        return None
    html = notices[-1]["data"].get("html") or ""
    return notices[-1] if ("القاعدة" in html or "بطاقة توقف وتحقق" in html) else None


def draft_question(blocks, key):
    block = next((b for b in blocks if b.get("id") == key and b.get("kind") == "question"), None)
    if not block or block["data"].get("mode") == "multiple":
        return None
    texts = [block["data"].get("situation") or ""] + [(w or {}).get("situation") or "" for w in (block.get("texts") or {}).values()]
    firsts = [t.split("\n")[0].strip() for t in texts if t.strip()]
    if not firsts or not firsts[0].startswith("مسودة"):
        return None  # the first line is no longer the draft
    return block


def add(LessonExperience, key, part, now):
    row = LessonExperience.objects.filter(lesson_id=key).first()
    if row is None:
        LessonExperience.objects.create(lesson_id=key, kind="designed", config={"parts": [part]}, draft={"parts": [part]},
                                        active=True, note=NOTE, published_at=now)
        return
    same = lambda p: p.get("type") == part["type"] and p.get("block") == part["block"]  # noqa: E731
    if any(same(p) for p in row.config.get("parts", [])):
        return
    row.config = {"parts": [*row.config.get("parts", []), part]}
    row.draft = {"parts": [*(row.draft or {}).get("parts", []), part]}
    row.published_at = row.published_at or now
    row.save()


def attach(apps, schema_editor):
    CourseVersion = apps.get_model("courses", "CourseVersion")
    LessonExperience = apps.get_model("courses", "LessonExperience")
    lessons = latest_lessons(CourseVersion)
    now = timezone.now()
    earlier = []
    for key in SECURITY:
        notice = rule_notice(lessons.get(key, []))
        if notice is None:
            break  # the card is built in order: a lesson without its rule ends it here
        add(LessonExperience, key, {"type": "card", "block": notice["id"], "earlier": list(earlier)}, now)
        earlier.append(notice["id"])
    for key, question in REWRITES.items():
        if draft_question(lessons.get(key, []), question):
            add(LessonExperience, key, {"type": "rewrite", "block": question, "line": 0}, now)


def detach(apps, schema_editor):
    LessonExperience = apps.get_model("courses", "LessonExperience")
    for row in LessonExperience.objects.filter(lesson_id__in=[*SECURITY, *REWRITES]):
        keep = lambda parts: [p for p in parts if p.get("type") not in ("card", "rewrite")]  # noqa: E731
        row.config = {"parts": keep(row.config.get("parts", []))}
        row.draft = {"parts": keep((row.draft or {}).get("parts", []))}
        if row.note == NOTE and not row.config["parts"]:
            row.delete()
        else:
            row.save()


class Migration(migrations.Migration):
    """Configuration only. Reversing removes the card and draft parts, and the two rows made only for the card."""

    dependencies = [("courses", "0017_experiences_for_every_lesson")]

    operations = [migrations.RunPython(attach, detach)]
