from django.contrib import admin
from django.contrib.auth.admin import GroupAdmin as BaseGroupAdmin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib import messages
from django.contrib.auth.models import Group
from django.template.response import TemplateResponse
from django.urls import reverse
from django.utils.translation import gettext_lazy as _

from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    ordering = ("email",)
    list_display = ("email", "full_name", "preferred_language", "is_active", "is_superuser")
    search_fields = ("email", "full_name")
    # No password summary: it shows parts of a stored hash. Passwords are changed through the Academy itself.
    fieldsets = (
        (None, {"fields": ("email",)}),
        (_("Profile"), {"fields": ("full_name", "preferred_language")}),
        (_("Access"), {"fields": ("is_active", "is_staff", "is_superuser", "groups")}),
        (_("Dates"), {"fields": ("last_login", "date_joined")}),
    )
    add_fieldsets = ((None, {"classes": ("wide",), "fields": ("email", "password1", "password2")}),)
    actions = ["issue_confirmation_link", "issue_reset_link"]

    # When email cannot be sent, the Administrator can hand one person the very link the email would have carried,
    # through a channel they already trust (in person or a known phone number). Same token, same expiry, single use;
    # shown once on a page that is never cached, never stored, and recorded in the audit log without the token.

    def _one(self, request, queryset):
        if queryset.count() != 1:
            self.message_user(request, _("Choose exactly one account"), messages.WARNING)
            return None
        return queryset.first()

    def _show(self, request, user, link, title, minutes):
        response = TemplateResponse(request, "admin/accounts/issued_link.html", {
            **self.admin_site.each_context(request), "title": title, "person": user, "link": link, "minutes": minutes,
            "opts": self.model._meta})
        response["Cache-Control"] = "no-store"
        response["Referrer-Policy"] = "no-referrer"
        return response

    @admin.action(description=_("Issue a confirmation link without email"))
    def issue_confirmation_link(self, request, queryset):
        from apps.core import audit
        from apps.core.site import site_url

        from . import registration

        user = self._one(request, queryset)
        if user is None:
            return None
        employee = getattr(user, "employee", None)
        if user.is_active or not registration._plain_employee(user) or registration._switched_off(employee):
            self.message_user(request, _("This account is not waiting for confirmation"), messages.WARNING)
            return None
        token = registration.issue(user)
        audit.record("auth.confirmation_link_issued_by_admin", request=request, target=user)
        return self._show(request, user, site_url() + reverse("verify_email", args=[token]),
                          _("Confirmation link"), int(registration.TOKEN_TTL.total_seconds() // 60))

    @admin.action(description=_("Issue a password link without email"))
    def issue_reset_link(self, request, queryset):
        from django.conf import settings

        from apps.core import audit

        from . import recovery

        user = self._one(request, queryset)
        if user is None:
            return None
        if not recovery.may_reset(user):
            self.message_user(request, _("This account cannot receive a password link"), messages.WARNING)
            return None
        audit.record("auth.reset_link_issued_by_admin", request=request, target=user)
        return self._show(request, user, recovery.link_for(user), _("Password link"),
                          int(settings.PASSWORD_RESET_TIMEOUT // 60))


admin.site.unregister(Group)


@admin.register(Group)
class GroupAdmin(BaseGroupAdmin):
    """Roles listed by a readable name: campaign_admin reads as campaign admin."""

    list_display = ("readable_name",)

    @admin.display(description=_("name"), ordering="name")
    def readable_name(self, group):
        return group.name.replace("_", " ")
