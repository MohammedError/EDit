"""Role definitions (Django groups + permissions). Roles are synced after every migrate.

A role grants permissions; views check permissions, never role names, so roles can evolve safely.
"""

from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.utils.translation import gettext_lazy as _

SYSTEM_ADMIN = "system_admin"
ACADEMY_ADMIN = "academy_admin"
CONTENT_EDITOR = "content_editor"
VIEWER = "viewer"

ROLE_LABELS = {
    SYSTEM_ADMIN: _("System administrator"),
    ACADEMY_ADMIN: _("Academy administrator"),
    CONTENT_EDITOR: _("Content editor"),
    VIEWER: _("Viewer"),
}

_PEOPLE_VIEW = ["people.view_employee", "people.view_department", "people.view_branch", "people.view_employeegroup"]
_PEOPLE_MANAGE = _PEOPLE_VIEW + [
    "people.add_employee",
    "people.change_employee",
    "people.import_employees",
    "people.export_employees",
    "people.add_department",
    "people.change_department",
    "people.add_branch",
    "people.change_branch",
    "people.add_employeegroup",
    "people.change_employeegroup",
]
_CAMPAIGN_VIEW = ["campaigns.view_campaign", "campaigns.view_message"]
_CAMPAIGN_DRAFT = _CAMPAIGN_VIEW + ["campaigns.add_campaign", "campaigns.change_campaign", "campaigns.send_test_email"]
_CAMPAIGN_MANAGE = _CAMPAIGN_DRAFT + [
    "campaigns.launch_campaign",
    "campaigns.retry_messages",
    "campaigns.verify_email_provider",
]

_CONTENT_VIEW = ["learning.view_program", "learning.view_lesson"]  # includes unpublished programs
_REPORTS = ["learning.view_reports", "learning.export_reports"]
_CERT_VIEW = ["certificates.view_certificate"]
_LEARNING_MANAGE = _CONTENT_VIEW + _REPORTS + _CERT_VIEW + [
    "learning.publish_program",
    "learning.grant_attempts",
    "certificates.issue_certificate",
    "certificates.revoke_certificate",
]

ROLE_PERMISSIONS = {
    SYSTEM_ADMIN: _PEOPLE_MANAGE + _CAMPAIGN_MANAGE + _LEARNING_MANAGE + ["core.view_auditlog"],
    ACADEMY_ADMIN: _PEOPLE_MANAGE + _CAMPAIGN_MANAGE + _LEARNING_MANAGE + ["core.view_auditlog"],
    # Editors write campaign drafts and preview/test them, but can never launch, publish or see people's results.
    CONTENT_EDITOR: _PEOPLE_VIEW[1:] + _CAMPAIGN_DRAFT + _CONTENT_VIEW,
    # Viewers read reports on screen; exporting personal data is an admin action.
    VIEWER: _PEOPLE_VIEW + _CAMPAIGN_VIEW + _CONTENT_VIEW + ["learning.view_reports"] + _CERT_VIEW,
}

MANAGEMENT_ROLES = set(ROLE_PERMISSIONS)


def sync_roles():
    from django.contrib.auth.models import Group, Permission

    for role, perm_names in ROLE_PERMISSIONS.items():
        group, _created = Group.objects.get_or_create(name=role)
        perms = []
        for name in perm_names:
            app_label, codename = name.split(".")
            perm = Permission.objects.filter(content_type__app_label=app_label, codename=codename).first()
            if perm is None:
                raise RuntimeError(f"Missing permission {name}; run migrations")
            perms.append(perm)
        group.permissions.set(perms)


def sync_roles_after_migrate(sender, app_config=None, **kwargs):
    # Only run once all our apps' permissions exist (the last app in INSTALLED_APPS).
    if app_config is not None and app_config.label == "campaigns":
        sync_roles()


def has_management_access(user):
    if not user.is_authenticated or not user.is_active:
        return False
    if user.is_superuser:
        return True
    return user.groups.filter(name__in=MANAGEMENT_ROLES).exists()


def user_roles(user):
    return [ROLE_LABELS.get(name, name) for name in user.groups.values_list("name", flat=True)]


def manage_access_required(view):
    @login_required
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not has_management_access(request.user):
            raise PermissionDenied
        return view(request, *args, **kwargs)

    return wrapper


def permission_required_403(*perms):
    """Login redirect for anonymous users, 403 for signed-in users lacking any of `perms`."""

    def decorator(view):
        @manage_access_required
        @wraps(view)
        def wrapper(request, *args, **kwargs):
            if not request.user.has_perms(perms):
                raise PermissionDenied
            return view(request, *args, **kwargs)

        return wrapper

    return decorator
