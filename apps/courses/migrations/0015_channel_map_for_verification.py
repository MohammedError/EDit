from django.db import migrations

# The Security Awareness lesson "real and formal verification" (التحقق الحقيقي والتحقق الشكلي), by the key of its draft
# lesson, which every version of the course published from that draft keeps. The channel map is attached only if the
# lesson is found with exactly the shape it was designed for: a question in a situation, two notices, numbered steps,
# a second question in a situation, a closing notice and its sources. Anywhere else (a local copy, the tests) nothing
# happens. The real party of each situation is named in the lesson's own words (its options), and each option's route
# follows what its own feedback says: the number already known reaches the supplier or the manager; a reply, the number
# in the email and a question to the sender go back through the message's channel; buying the cards acts on the message.
LESSON = "a80b07d6-256c-4f73-99da-57be6f305433"
SHAPE = ["question", "notice", "notice", "steps", "question", "notice", "sources"]
REAL = [{"ar": "المورد", "en": "the supplier"}, {"ar": "مديرك", "en": "your manager"}]
PARTY = {"ar": "الشخص أو الجهة", "en": "the person or organisation"}  # the real check notice's own words
ROUTES = [{"o2": "known", "o1": "same", "o0": "same"}, {"o2": "known", "o1": "same", "o0": "act"}]


def attach(apps, schema_editor):
    CourseVersion = apps.get_model("courses", "CourseVersion")
    LessonExperience = apps.get_model("courses", "LessonExperience")
    for version in CourseVersion.objects.order_by("-published_at", "-pk"):  # the newest version that has the lesson decides
        for module in version.snapshot.get("modules", []):
            for lesson in module.get("lessons", []):
                if lesson.get("id") != LESSON:
                    continue
                blocks = lesson.get("blocks", [])
                if [b.get("kind") for b in blocks] != SHAPE:
                    return
                questions = [blocks[0], blocks[4]]
                if any({o["key"] for o in q["data"]["options"]} != set(r) for q, r in zip(questions, ROUTES)):
                    return
                config = {"scenes": [
                    {"type": "message", "block": blocks[0]["id"], "real": REAL[0], "routes": ROUTES[0]},
                    {"type": "compare", "blocks": [blocks[1]["id"], blocks[2]["id"]], "real": PARTY},
                    {"type": "message", "block": blocks[4]["id"], "real": REAL[1], "routes": ROUTES[1]},
                    {"type": "rule", "block": blocks[5]["id"], "real": PARTY},
                ]}
                LessonExperience.objects.update_or_create(lesson_id=LESSON, defaults={
                    "kind": "channels", "config": config, "active": True,
                    "note": "Security Awareness: real and formal verification (docs/academy/experience/verification-lab.md)"})
                return


def detach(apps, schema_editor):
    apps.get_model("courses", "LessonExperience").objects.filter(lesson_id=LESSON).delete()


class Migration(migrations.Migration):
    """The channel map over one existing lesson. Configuration only: the lesson, its versions and every learner record
    are untouched; reversing removes the configuration and the lesson shows as before."""

    dependencies = [("courses", "0014_lesson_experience")]

    operations = [migrations.RunPython(attach, detach)]
