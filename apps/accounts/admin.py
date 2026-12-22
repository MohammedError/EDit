from django.contrib import admin
from django.contrib.auth.admin import GroupAdmin as BaseGroupAdmin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import Group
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


admin.site.unregister(Group)


@admin.register(Group)
class GroupAdmin(BaseGroupAdmin):
    """Roles listed by a readable name: campaign_admin reads as campaign admin."""

    list_display = ("readable_name",)

    @admin.display(description=_("name"), ordering="name")
    def readable_name(self, group):
        return group.name.replace("_", " ")
