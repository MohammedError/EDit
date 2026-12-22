from django.contrib import admin

from .models import Campaign, Message


@admin.register(Campaign)
class CampaignAdmin(admin.ModelAdmin):
    list_display = ("name", "kind", "status", "test_mode", "created_at", "finished_at")
    list_filter = ("status", "kind")


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ("campaign", "recipient_email", "language", "status", "attempts", "error_code", "updated_at")
    list_filter = ("status", "language")
    search_fields = ("recipient_email", "provider_message_id")
    readonly_fields = [f.name for f in Message._meta.fields]


# The earlier product is retired from the Academy: its records stay in the database but leave the admin site.
from django.conf import settings as _settings  # noqa: E402

if not _settings.LEGACY_EMPLOYEE_PORTAL:
    for _model in (Campaign, Message):
        admin.site.unregister(_model)
