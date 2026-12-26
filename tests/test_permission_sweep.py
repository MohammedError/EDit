"""Every management route refuses people who should not reach it, checked on the server for each URL pattern.

The sweep walks the whole URL configuration, fills placeholders with values that match nothing, and asks as an
anonymous visitor and as an ordinary employee. A page that answers 200 to either is a hole, whatever the interface
shows or hides.
"""

import uuid

import pytest
from django.urls import URLPattern, URLResolver, get_resolver

from apps.accounts.models import User
from apps.people.models import Employee

pytestmark = pytest.mark.django_db

PROTECTED = ("manage/", "studio/", "system-admin/")
OPEN = ("/system-admin/login/",)  # a sign-in form is meant to answer; Caddy also closes /system-admin to the internet
FILL = {"uuid": str(uuid.uuid4()), "int": "987654", "slug": "nothing-here", "str": "nothing-here", "path": "nothing/here"}


def routes(resolver=None, prefix=""):
    for entry in (resolver or get_resolver()).url_patterns:
        pattern = prefix + str(entry.pattern)
        if isinstance(entry, URLResolver):
            yield from routes(entry, pattern)
        elif isinstance(entry, URLPattern):
            yield pattern


def concrete(pattern):
    """Turn a route such as `manage/x/<uuid:pk>/` into a real path. Regular expression routes are skipped."""
    if pattern.startswith("^") or "(?" in pattern:
        return None
    out = pattern
    while "<" in out:
        start = out.index("<")
        end = out.index(">", start)
        inside = out[start + 1:end]
        kind = inside.split(":")[0] if ":" in inside else "str"
        out = out[:start] + FILL.get(kind, "nothing-here") + out[end + 1:]
    return "/" + out


def protected_paths():
    seen = []
    for pattern in routes():
        path = concrete(pattern)
        if path and path.lstrip("/").startswith(PROTECTED) and path not in OPEN and path not in seen:
            seen.append(path)
    return seen


def test_the_sweep_finds_the_management_routes():
    paths = protected_paths()
    assert len(paths) > 40
    assert any(p.startswith("/manage/email-provider") for p in paths)
    assert any(p.startswith("/studio/") for p in paths)


def test_no_management_route_answers_an_anonymous_visitor(client):
    holes = []
    for path in protected_paths():
        for method in (client.get, client.post):
            response = method(path)
            if response.status_code == 200:
                holes.append((method.__name__, path))
    assert not holes


def test_no_management_route_answers_an_ordinary_employee(client):
    user = User.objects.create_user(email="sweep@example.test", password="Sweep-pass-12345", full_name="Sweep")
    Employee.objects.create(full_name="Sweep", email=user.email, user=user, source=Employee.Source.ACADEMY)
    client.force_login(user)
    holes = []
    for path in protected_paths():
        for method in (client.get, client.post):
            response = method(path)
            if response.status_code == 200:
                holes.append((method.__name__, path))
    assert not holes


# ---- Roles ---------------------------------------------------------------------------------------------------
# The role lists in apps/accounts/roles.py keep the permissions of the retired apps' models: groups are synced from them
# in production, and those tables (with their permission rows) are still there.


def test_role_permissions():
    from apps.accounts.roles import CAMPAIGN_ADMIN, CONTENT_EDITOR, REPORTING_VIEWER, ROLE_PERMISSIONS

    assert "awareness.export_results" in ROLE_PERMISSIONS[CAMPAIGN_ADMIN]
    assert "awareness.revoke_awarenesscertificate" in ROLE_PERMISSIONS[CAMPAIGN_ADMIN]
    assert "awareness.view_results" in ROLE_PERMISSIONS[REPORTING_VIEWER]
    assert "awareness.export_results" not in ROLE_PERMISSIONS[REPORTING_VIEWER]
    assert not [p for p in ROLE_PERMISSIONS[CONTENT_EDITOR] if p.startswith("awareness.")]
    # The Academy sends no campaigns or broadcasts, so no role can hold a right to them.
    assert not [p for perms in ROLE_PERMISSIONS.values() for p in perms if p.split(".")[0] in ("campaigns", "mailings")]


def test_old_role_groups_are_renamed_without_losing_members():
    from importlib import import_module

    from django.apps import apps as django_apps
    from django.contrib.auth.models import Group

    from apps.accounts.roles import CAMPAIGN_ADMIN, REPORTING_VIEWER

    migration = import_module("apps.accounts.migrations.0003_rename_role_groups")
    # Merge path: the new group already exists (created by sync_roles after migrate).
    old = Group.objects.create(name="academy_admin")
    member = User.objects.create_user(email="old.admin@example.com", password="correct-horse-battery-staple")
    member.groups.add(old)
    migration.forwards(django_apps, None)
    assert not Group.objects.filter(name="academy_admin").exists()
    assert member.groups.filter(name=CAMPAIGN_ADMIN).exists()
    # Rename path: only the old group exists.
    Group.objects.filter(name=REPORTING_VIEWER).delete()
    viewer_group = Group.objects.create(name="viewer")
    member.groups.add(viewer_group)
    migration.forwards(django_apps, None)
    viewer_group.refresh_from_db()
    assert viewer_group.name == REPORTING_VIEWER
