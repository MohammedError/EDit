import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models

# The first experience was written as {"scenes": [...]} with the types message, compare and rule. Experiences are now a
# list of parts of registered types (apps/courses/experiences.py); the same content in the new names.
NAMES = {"message": "channel", "compare": "compare", "rule": "rule"}


def to_parts(apps, schema_editor):
    LessonExperience = apps.get_model("courses", "LessonExperience")
    for row in LessonExperience.objects.all():
        scenes = (row.config or {}).get("scenes")
        if scenes is None:
            continue
        parts = [{**{k: v for k, v in s.items() if k != "type"}, "type": NAMES.get(s.get("type"), s.get("type"))} for s in scenes]
        row.config = {"parts": parts}
        row.draft = {"parts": parts}
        row.kind = "designed"
        row.save(update_fields=["config", "draft", "kind"])


def to_scenes(apps, schema_editor):
    back = {v: k for k, v in NAMES.items()}
    LessonExperience = apps.get_model("courses", "LessonExperience")
    for row in LessonExperience.objects.all():
        parts = (row.config or {}).get("parts")
        if parts is None:
            continue
        row.config = {"scenes": [{**{k: v for k, v in p.items() if k != "type"}, "type": back.get(p.get("type"), p.get("type"))}
                                 for p in parts if p.get("type") in back]}
        row.kind = "channels"
        row.save(update_fields=["config", "kind"])


class Migration(migrations.Migration):
    """Experiences gain a draft that authors edit in the Creation Center, who published them and when, and the general
    kind "designed". New columns only, with defaults; the one existing experience keeps its content under the new
    names. No lesson, version or learner record changes."""

    dependencies = [("courses", "0015_channel_map_for_verification"), migrations.swappable_dependency(settings.AUTH_USER_MODEL)]

    operations = [
        migrations.AlterField(model_name="lessonexperience", name="kind",
                              field=models.CharField(choices=[("channels", "Channel map"), ("designed", "Designed experience")],
                                                     default="designed", max_length=20)),
        migrations.AddField(model_name="lessonexperience", name="draft", field=models.JSONField(blank=True, default=dict)),
        migrations.AddField(model_name="lessonexperience", name="updated_at", field=models.DateTimeField(auto_now=True)),
        migrations.AddField(model_name="lessonexperience", name="published_at", field=models.DateTimeField(blank=True, null=True)),
        migrations.AddField(model_name="lessonexperience", name="published_by",
                            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL,
                                                    related_name="+", to=settings.AUTH_USER_MODEL)),
        migrations.RunPython(to_parts, to_scenes),
    ]
