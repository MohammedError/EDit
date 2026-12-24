# Account emails carry a six-digit code instead of a link (24 December 2026).

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('accounts', '0005_administrator_sign_in'),
    ]

    operations = [
        migrations.AddField(
            model_name='emailverification',
            name='purpose',
            field=models.CharField(choices=[('verify', 'verify'), ('reset', 'reset')], default='verify', max_length=10),
        ),
        migrations.AddField(
            model_name='emailverification',
            name='code_hash',
            field=models.CharField(blank=True, default='', max_length=64),
        ),
        migrations.AddField(
            model_name='emailverification',
            name='attempts',
            field=models.PositiveSmallIntegerField(default=0),
        ),
        migrations.AddField(
            model_name='adminlink',
            name='code_hash',
            field=models.CharField(blank=True, default='', max_length=64),
        ),
        migrations.AddField(
            model_name='adminlink',
            name='attempts',
            field=models.PositiveSmallIntegerField(default=0),
        ),
    ]
