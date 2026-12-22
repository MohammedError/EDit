import re

from django.contrib import admin
from django.shortcuts import redirect
from django.utils.translation import gettext_lazy as _

from .models import AuditLog


def _plain(value):
    """A stored code read as words (course.published reads as course published)."""
    return " ".join(re.sub(r"[\W_]+", " ", str(value or "")).split())


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    """Read only, and read as words: the full record with its details lives on the Academy audit page."""

    list_display = ("created_at", "actor_label", "action_words", "target_words")
    list_display_links = None
    search_fields = ("actor_label", "action", "target_label")

    @admin.display(description=_("Action"))
    def action_words(self, entry):
        return _plain(entry.action)

    @admin.display(description=_("Target"))
    def target_words(self, entry):
        return _plain(f"{entry.target_type} {entry.target_label}")

    def change_view(self, request, object_id, form_url="", extra_context=None):
        return redirect("admin:core_auditlog_changelist")

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
