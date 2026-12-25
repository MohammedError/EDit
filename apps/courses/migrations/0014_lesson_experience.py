from django.db import migrations, models


class Migration(migrations.Migration):
    """Designed experiences over a lesson's own content (apps/courses/experiences.py). A new table only: no lesson, version
    or learner record changes."""

    dependencies = [("courses", "0013_individual_training")]

    operations = [
        migrations.CreateModel(
            name="LessonExperience",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("lesson_id", models.CharField(max_length=36, unique=True)),
                ("kind", models.CharField(choices=[("channels", "Channel map")], max_length=20)),
                ("config", models.JSONField(default=dict)),
                ("active", models.BooleanField(default=True)),
                ("note", models.CharField(blank=True, max_length=200)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
            ],
        ),
    ]
