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
    assert any(p.startswith("/manage/messages/broadcasts") for p in paths)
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
