"""The Academy stops being a mailing platform: the campaigns and mailings apps (campaigns, broadcasts, recipient lists,
course announcements and reminders) are removed from the product.

This migration:
1. keeps the mail server's verification record by copying it from campaigns_providerverification into the outbox,
   so real sending stays enabled for the server that was already proven;
2. drops every table of the two retired apps;
3. forgets their migration history, content types and permissions, so nothing refers to them any more.

It is safe on a new database (none of those tables exist) and on a database that has them. Take a verified backup
before running it on live data: the dropped tables cannot be brought back from this migration.
"""

from django.db import migrations

RETIRED = ("campaigns", "mailings")
COPIED = ("id", "fingerprint", "sent_to", "code_hash", "created_by_id", "created_at", "verified_at", "failed_attempts")


def retire(apps, schema_editor):
    connection = schema_editor.connection
    quote = schema_editor.quote_name
    tables = connection.introspection.table_names()
    with connection.cursor() as cursor:
        if "campaigns_providerverification" in tables:
            columns = ", ".join(quote(c) for c in COPIED)
            cursor.execute(f"INSERT INTO {quote('outbox_providerverification')} ({columns}) "
                           f"SELECT {columns} FROM {quote('campaigns_providerverification')}")
            if connection.vendor == "postgresql":
                cursor.execute("SELECT setval(pg_get_serial_sequence('outbox_providerverification', 'id'), "
                               "COALESCE((SELECT MAX(id) FROM outbox_providerverification), 1))")
        doomed = [t for t in tables if t.split("_", 1)[0] in RETIRED]
        # Join tables and children first, then their parents.
        doomed.sort(key=lambda t: (t.count("_"), len(t)), reverse=True)
        for table in doomed:
            suffix = " CASCADE" if connection.vendor == "postgresql" else ""
            cursor.execute(f"DROP TABLE IF EXISTS {quote(table)}{suffix}")
        cursor.execute("DELETE FROM django_migrations WHERE app IN (%s, %s)", RETIRED)

    ContentType = apps.get_model("contenttypes", "ContentType")
    # Deleting the content types also deletes their permissions and every group's or user's hold on them.
    ContentType.objects.filter(app_label__in=RETIRED).delete()


class Migration(migrations.Migration):

    dependencies = [
        ("outbox", "0005_transactional_only"),
        ("contenttypes", "0002_remove_content_type_name"),
        ("auth", "0012_alter_user_first_name_max_length"),
    ]

    operations = [migrations.RunPython(retire, migrations.RunPython.noop)]
