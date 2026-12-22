from django.apps import AppConfig
from django.db.models.signals import post_migrate


class AccountsConfig(AppConfig):
    name = "apps.accounts"
    label = "accounts"

    def ready(self):
        from .roles import sync_roles_after_migrate

        post_migrate.connect(sync_roles_after_migrate, dispatch_uid="accounts.sync_roles")

        from django.contrib import admin
        from django.db.models.signals import m2m_changed

        from .guard import keep_full_role_for_administrator, only_the_administrator
        from .models import User

        # The low-level admin site is the Administrator's alone (staff flags and permissions are not enough).
        admin.site.has_permission = only_the_administrator
        # Its own name and empty values in words, never Django defaults or a dash.
        from django.utils.translation import gettext_lazy as _

        admin.site.site_header = admin.site.site_title = _("Academy administration")
        admin.site.index_title = _("Records")
        admin.site.empty_value_display = ""
        # The full role cannot be given to anyone else, whatever adds it.
        m2m_changed.connect(keep_full_role_for_administrator, sender=User.groups.through, dispatch_uid="accounts.full_role")
