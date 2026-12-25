from django.db import migrations
from django.utils import timezone

# The designed experience of every lesson of the four courses (docs/academy/experience/lessons.md), by the key of its
# draft lesson, which every version published from that draft keeps. Each part is built from the lesson as published
# and attached only where it fits: a path of decisions over the lesson's own questions (two or more), the details
# explorer over unfolding details (two items or more), and the channel map in situations of the Security course, each
# option's route following what its own feedback says and the real party named in the lesson's own words. A part that
# does not fit is left out; a lesson where nothing fits, or that already has an experience, is left alone. Four lessons
# stay as they are by decision (one question each): c13f3eb5, 121abd29, 112d435b, 49ea4fac.
# Anywhere the lessons are not found (a local copy, the tests) nothing happens.

PATH, EXPLORE = "decisions", "explorer"


def channel(block, real, routes):
    return {"type": "channel", "block": block, "real": real, "routes": routes}


LESSONS = {
    # Security Awareness
    "1b1386ee-2955-446f-b0bc-0a5eb988f411": [EXPLORE, PATH],
    "10fe2c86-913c-4c16-ba1d-0832d1f6a508": [PATH,
        channel("342eb9a2-a94d-45dd-a954-94a4dad4b174", {"ar": "شركة التوصيل", "en": "the delivery company"},
                {"o0": "same", "o1": "same", "o2": "known"}),
        channel("808c9a26-a2e5-4bd7-976a-28195214ad34", {"ar": "زميل تعرفه", "en": "a colleague you know"},
                {"o0": "act", "o1": "known", "o2": "same"})],
    "284a2fb6-3398-460d-86da-5fcee2d4c6f3": [PATH,
        channel("42594af6-50cb-4c92-abb5-20a0e4467b9c", {"ar": "الدعم التقني", "en": "technical support"},
                {"o0": "act", "o1": "same", "o2": "known"}),
        channel("0e579f95-9755-416b-bfe7-1509923838cf", {"ar": "مديرك", "en": "your manager"},
                {"o0": "act", "o1": "act", "o2": "known"})],
    "5b0823c5-541b-4105-9ca0-79ae173f8290": [PATH],
    "7f19aee1-b09d-4a8f-b047-3e745dfeb31d": [PATH,
        channel("a65b5aa0-ad51-46d6-9b24-c4f43b4c0106", {"ar": "الجهة", "en": "the organisation"},
                {"o0": "act", "o1": "known", "o2": "act"}),
        channel("ccc18757-f055-4f75-a991-c61d69497f5b", {"ar": "مديرك", "en": "your manager"},
                {"o0": "act", "o1": "same", "o2": "known"})],
    "60b7ecf6-5de7-4ea6-83a9-163bd0b149bd": [PATH],
    # Marketing Basics
    "85d85036-bceb-47f4-ba4c-c5ddd4e7c50b": [PATH],
    "00c2e665-953c-4982-9ab5-d6335a24fcf9": [PATH],
    "b81b165d-deb2-4f6b-8213-d57ea06bae2a": [PATH],
    "68543f20-20b2-47dc-9f16-0b0a8436d16c": [PATH],
    "a3a45166-ebdc-4dd4-9983-322fa4f8f167": [PATH],
    "94ddf6e0-27cd-47de-9356-6bb76e97cc0b": [PATH],
    "e83f6432-cd40-4277-90d1-21b968b99c78": [PATH],
    # Work Devices
    "53ab7c2d-72f6-4edd-b520-f86664cfd6c9": [PATH],
    "ac5e2916-433a-4af2-aa1c-7894e524aef5": [PATH],
    "adacb1d7-b152-4235-beab-95317c2f1702": [PATH],
    "f815cc61-7589-46ea-992b-645bdc5b4fa7": [PATH],
    "abbc6ad8-816f-448a-836d-952d02f491fc": [PATH],
    "b3714591-ccb0-4c91-8494-ca071d8fcacf": [PATH],
    "dd0afadc-e5aa-4ed8-b4f4-e52fba90a7d3": [PATH],
    "4d799058-5c34-48a6-8c74-c7bda4a26ab8": [PATH],
    # AI at Work
    "511f4c86-0176-4d5b-8b27-a1de7b85bf9c": [EXPLORE, PATH],
    "9e32fbf4-9c07-4658-ad4e-8ca234129a9f": [EXPLORE, PATH],
    "2845b276-4468-4472-b781-a376022d7252": [PATH],
    "5d244df3-c16d-411a-bce0-1ce5f5d55849": [PATH],
    "c76fa6b0-dbdc-4df6-b2ac-0ee515de5496": [PATH],
    "886fd238-eb82-4682-8c80-4cbf783dd618": [PATH],
}
# The lesson that already carries the channel map (0015): the path of decisions joins it.
WITH_MAP = "a80b07d6-256c-4f73-99da-57be6f305433"
NOTE = "Designed experience for every lesson (docs/academy/experience/lessons.md)"


def build(blocks, wanted):
    parts = []
    questions = [b["id"] for b in blocks if b.get("kind") == "question"]
    for want in wanted:
        if want == PATH and len(questions) >= 2:
            parts.append({"type": "decisions", "blocks": questions})
        elif want == EXPLORE:
            found = next((b for b in blocks if b.get("kind") == "details" and len(b["data"].get("items", [])) >= 2), None)
            if found:
                parts.append({"type": "explorer", "block": found["id"]})
        elif isinstance(want, dict):
            block = next((b for b in blocks if b.get("id") == want["block"] and b.get("kind") == "question"), None)
            if block and block["data"].get("situation") and {o["key"] for o in block["data"]["options"]} == set(want["routes"]):
                parts.append(want)
    return parts


def latest_lessons(CourseVersion):
    """Every lesson key with its blocks as the newest version that has it published them."""
    found = {}
    for version in CourseVersion.objects.order_by("published_at", "pk"):  # newer versions overwrite older ones
        for module in version.snapshot.get("modules", []):
            for lesson in module.get("lessons", []):
                found[lesson.get("id")] = lesson.get("blocks", [])
    return found


def attach(apps, schema_editor):
    CourseVersion = apps.get_model("courses", "CourseVersion")
    LessonExperience = apps.get_model("courses", "LessonExperience")
    lessons = latest_lessons(CourseVersion)
    now = timezone.now()
    for key, wanted in LESSONS.items():
        if key not in lessons or LessonExperience.objects.filter(lesson_id=key).exists():
            continue
        parts = build(lessons[key], wanted)
        if parts:
            LessonExperience.objects.create(lesson_id=key, kind="designed", config={"parts": parts},
                                            draft={"parts": parts}, active=True, note=NOTE, published_at=now)
    row = LessonExperience.objects.filter(lesson_id=WITH_MAP).first()
    if row and WITH_MAP in lessons and not any(p.get("type") == "decisions" for p in row.config.get("parts", [])):
        path = build(lessons[WITH_MAP], [PATH])
        if path:
            row.config = {"parts": path + row.config.get("parts", [])}
            row.draft = {"parts": path + (row.draft or {}).get("parts", row.config["parts"][1:])}
            row.published_at = row.published_at or now
            row.save()


def detach(apps, schema_editor):
    LessonExperience = apps.get_model("courses", "LessonExperience")
    LessonExperience.objects.filter(lesson_id__in=list(LESSONS), note=NOTE).delete()
    row = LessonExperience.objects.filter(lesson_id=WITH_MAP).first()
    if row:
        row.config = {"parts": [p for p in row.config.get("parts", []) if p.get("type") != "decisions"]}
        row.draft = {"parts": [p for p in (row.draft or {}).get("parts", []) if p.get("type") != "decisions"]}
        row.save()


class Migration(migrations.Migration):
    """Configuration only: lessons, versions and every learner record are untouched. Reversing removes what this added
    and every lesson shows as it did before."""

    dependencies = [("courses", "0016_experience_parts_and_drafts")]

    operations = [migrations.RunPython(attach, detach)]
