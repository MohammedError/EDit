from django.contrib import admin

from .models import Portrait, Branch, Department, Employee, EmployeeGroup

admin.site.register([Department, Branch, EmployeeGroup])


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ("full_name", "email", "preferred_language", "department", "branch", "employment_status", "email_status")
    list_filter = ("preferred_language", "employment_status", "email_status", "department", "branch")
    search_fields = ("full_name", "email")


@admin.register(Portrait)
class PortraitAdmin(admin.ModelAdmin):
    """Portraits wait here for approval (apps/people/portraits.py). Approving shows a portrait only where its employee
    agreed (visibility); a new photograph for the same employee needs approving again."""

    list_display = ("employee", "visibility", "approved_at", "findings", "received_at")
    list_filter = ("visibility",)
    search_fields = ("employee__full_name", "employee__email")
    readonly_fields = ("employee", "preview", "original_name", "original_sha256", "received_at", "quality", "processing",
                       "approved_at", "approved_by")
    fields = ("employee", "preview", "visibility", "consent_note", "focus_x", "focus_y", "approved_at", "approved_by",
              "original_name", "original_sha256", "received_at", "quality", "processing")
    actions = ["approve", "withdraw"]

    @admin.display(description="findings")
    def findings(self, obj):
        return " ".join((obj.quality or {}).get("flags", [])) or "none"

    @admin.display(description="preview")
    def preview(self, obj):
        from django.urls import reverse
        from django.utils.html import format_html

        if not obj.pk or not obj.derived:
            return "none"
        return format_html('<img src="{}" width="240" height="300" alt="" style="object-fit:cover">',
                           reverse("portrait", args=[obj.pk, "derived"]))

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        if change and {"focus_x", "focus_y"} & set(form.changed_data):
            from . import portraits

            portraits.regenerate(obj)

    @admin.action(description="Approve the selected portraits")
    def approve(self, request, queryset):
        from django.utils import timezone

        queryset.update(approved_at=timezone.now(), approved_by=request.user)

    @admin.action(description="Withdraw approval")
    def withdraw(self, request, queryset):
        queryset.update(approved_at=None, approved_by=None)
