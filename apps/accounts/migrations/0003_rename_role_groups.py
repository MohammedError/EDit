"""Rename two role groups so the names match the product: academy_admin -> campaign_admin, viewer -> reporting_viewer.

Members keep their access: the group row is renamed in place (or, if the new group already exists, members are
moved across and the old group removed). Permissions are re-synced by sync_roles() after every migrate.
"""

from django.db import migrations

RENAMES = {"academy_admin": "campaign_admin", "viewer": "reporting_viewer"}


def _rename(apps, mapping):
    Group = apps.get_model("auth", "Group")
    for old_name, new_name in mapping.items():
        old = Group.objects.filter(name=old_name).first()
        if old is None:
            continue
        new = Group.objects.filter(name=new_name).first()
        if new is None:
            old.name = new_name
            old.save(update_fields=["name"])
            continue
        for user in old.user_set.all():
            user.groups.add(new)
        old.delete()


def forwards(apps, schema_editor):
    _rename(apps, RENAMES)


def backwards(apps, schema_editor):
    _rename(apps, {new: old for old, new in RENAMES.items()})


class Migration(migrations.Migration):
    dependencies = [
        ("accounts", "0002_logintoken"),
        ("auth", "0012_alter_user_first_name_max_length"),
    ]

    operations = [migrations.RunPython(forwards, backwards)]
