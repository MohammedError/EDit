from django.db import migrations, models


class Migration(migrations.Migration):
    """Training for one employee: the name and address the Administrator gave at the start. Both empty for every other
    course, so existing courses are untouched."""

    dependencies = [("courses", "0012_personal_assignment")]

    operations = [
        migrations.AddField(model_name="course", name="recipient_name", field=models.CharField(blank=True, default="", max_length=200)),
        migrations.AddField(model_name="course", name="recipient_email", field=models.EmailField(blank=True, default="", max_length=254)),
    ]
