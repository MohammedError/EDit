"""Django admin (superusers only): a read-only window onto awareness records, plus the open/closed switch.

Sign-in codes and participant sessions are deliberately not registered: their nonces and token hashes are
credentials and have no business on a screen. Day-to-day work happens in /manage/awareness/.
"""

from django.contrib import admin

from .models import AwarenessCertificate, CertificateEvent, Experience, Participation


class ReadOnlyAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Experience)
class ExperienceAdmin(admin.ModelAdmin):
    list_display = ("slug", "title_en", "content_version", "pass_mark", "is_open", "updated_at")
    readonly_fields = ("slug", "title_ar", "title_en", "content_version", "content_hash", "pass_mark",
                       "question_count", "scene_count", "updated_at")
    fields = ("is_open", *readonly_fields)

    def has_add_permission(self, request):
        return False  # rows are created from content/awareness/experience.json

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Participation)
class ParticipationAdmin(ReadOnlyAdmin):
    list_display = ("employee", "display_name", "language", "status", "attempts_count", "best_correct", "completed_at")
    list_filter = ("status", "language")
    search_fields = ("employee__email", "employee__full_name", "display_name")


@admin.register(AwarenessCertificate)
class AwarenessCertificateAdmin(ReadOnlyAdmin):
    list_display = ("public_id", "holder_name", "status", "completed_at", "issued_at", "revoked_at")
    list_filter = ("status", "language")
    search_fields = ("public_id", "holder_name", "participation__employee__email")


@admin.register(CertificateEvent)
class CertificateEventAdmin(ReadOnlyAdmin):
    list_display = ("certificate", "action", "actor", "at")
    list_filter = ("action",)


# The earlier product is retired from the Academy: its records stay in the database but leave the admin site.
from django.conf import settings as _settings  # noqa: E402

if not _settings.LEGACY_EMPLOYEE_PORTAL:
    for _model in (Experience, Participation, AwarenessCertificate, CertificateEvent):
        admin.site.unregister(_model)
