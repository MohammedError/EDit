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

    list_display = ("employee", "visibility", "approved_at", "quality_verdict", "findings", "received_at")
    list_filter = ("visibility",)
    search_fields = ("employee__full_name", "employee__email")
    readonly_fields = ("employee", "preview", "original_name", "original_sha256", "received_at", "quality", "processing",
                       "approved_at", "approved_by")
    fields = ("employee", "preview", "visibility", "consent_note", "focus_x", "focus_y", "approved_at", "approved_by",
              "original_name", "original_sha256", "received_at", "quality", "processing")
    actions = ["approve", "withdraw"]

    @admin.display(description="quality")
    def quality_verdict(self, obj):
        from . import portraits

        verdict, reasons = portraits.verdict(obj.quality, obj.processing)
        return " ".join([verdict, *reasons])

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
        from apps.core import audit

        changed = set(form.changed_data) if change else set()
        reapprove = bool(changed & {"visibility", "consent_note"}) and obj.approved_at is not None
        if reapprove:
            # Who may see a face follows the employee's consent: a changed consent level or note is approved again
            # before the portrait is shown anywhere, so nobody can widen it by editing one field.
            obj.approved_at = obj.approved_by = None
        super().save_model(request, obj, form, change)
        if changed & {"visibility", "consent_note"}:
            audit.record("portrait.consent_changed", request=request, target=obj,
                         details={"visibility": obj.visibility, "approval_cleared": reapprove})
        if change and {"focus_x", "focus_y"} & changed:
            from . import portraits

            portraits.regenerate(obj)

    @admin.action(description="Approve the selected portraits")
    def approve(self, request, queryset):
        """Approve only what can honestly be shown: a portrait whose consent is hidden, that has no consent note (how and
        when the employee agreed) or whose photograph needs a better original stays waiting, and the reason is said."""
        from django.contrib import messages
        from django.utils import timezone

        from apps.core import audit

        approved, waiting = 0, []
        for portrait in queryset.select_related("employee"):
            if portrait.visibility == Portrait.Visibility.HIDDEN:
                waiting.append(f"{portrait.employee} has not agreed to be shown")
                continue
            if not portrait.consent_note.strip():
                waiting.append(f"{portrait.employee} has no consent note")
                continue
            from . import portraits

            verdict, reasons = portraits.verdict(portrait.quality, portrait.processing)
            if verdict == "needs a better original":
                waiting.append(f"{portrait.employee} needs a better original because the photograph is {' and '.join(reasons)}")
                continue
            portrait.approved_at, portrait.approved_by = timezone.now(), request.user
            portrait.save(update_fields=["approved_at", "approved_by"])
            audit.record("portrait.approved", request=request, target=portrait, details={"visibility": portrait.visibility})
            approved += 1
        self.message_user(request, f"approved {approved}")
        for reason in waiting:
            self.message_user(request, f"still waiting because {reason}", level=messages.WARNING)

    @admin.action(description="Withdraw approval")
    def withdraw(self, request, queryset):
        from apps.core import audit

        for portrait in queryset.exclude(approved_at=None):
            portrait.approved_at = portrait.approved_by = None
            portrait.save(update_fields=["approved_at", "approved_by"])
            audit.record("portrait.withdrawn", request=request, target=portrait, details={})
