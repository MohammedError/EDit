"""Shared fixtures. All people and addresses are fictitious (example.com / example.org, RFC 2606)."""

import pytest
from django.contrib.auth.models import Group

from apps.accounts.models import User
from apps.accounts.roles import ACADEMY_ADMIN, CONTENT_EDITOR, VIEWER
from apps.people.models import Department, Employee


@pytest.fixture(autouse=True)
def _settings(settings):
    settings.EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
    settings.EMAIL_TEST_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
    settings.EMAIL_TEST_MODE = True
    # Tests that switch to real sending exercise the provider path; test_email_pilot covers the fail-safe.
    settings.EMAIL_PILOT_RECIPIENTS = []
    settings.EMAIL_ALLOW_ALL_RECIPIENTS = True
    settings.CACHES = {"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"}}
    settings.CELERY_TASK_ALWAYS_EAGER = False
    settings.STORAGES = {
        "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
        "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
    }
    settings.SECURE_SSL_REDIRECT = False
    settings.AXES_ENABLED = True


@pytest.fixture(autouse=True)
def _no_broker(monkeypatch):
    """Record enqueued tasks instead of talking to Redis; tests run them explicitly."""
    from apps.campaigns import tasks

    calls = []
    monkeypatch.setattr(tasks.send_message, "delay", lambda pk: calls.append(pk))
    return calls


@pytest.fixture(autouse=True)
def queued_code_emails(monkeypatch):
    """Sign-in code emails are queued, not sent; tests deliver them explicitly with deliver_code_email()."""
    from apps.awareness import tasks as awareness_tasks

    queued = []
    monkeypatch.setattr(awareness_tasks.send_code_email, "delay", lambda pk: queued.append(pk))
    return queued


@pytest.fixture(autouse=True)
def legacy_portal(settings):
    """The earlier portal's own tests still exercise its pages; production turns it off."""
    settings.LEGACY_EMPLOYEE_PORTAL = True
    settings.LOGIN_URL = settings.LOGOUT_REDIRECT_URL = "sign_in"


@pytest.fixture(autouse=True)
def queued_certificate_emails(monkeypatch):
    """Certificate emails are queued, not sent; tests deliver them explicitly with deliver_certificate_email()."""
    from apps.awareness import tasks as awareness_tasks

    queued = []
    monkeypatch.setattr(awareness_tasks.send_certificate_email, "delay", lambda pk: queued.append(pk))
    return queued


def make_user(email, role=None, **extra):
    user = User.objects.create_user(email=email, password="correct-horse-battery-staple", **extra)
    if role:
        user.groups.add(Group.objects.get(name=role))
    return user


@pytest.fixture
def admin_user(db):
    return make_user("admin@example.com", ACADEMY_ADMIN, full_name="Academy Admin", preferred_language="en")


@pytest.fixture
def editor_user(db):
    return make_user("editor@example.com", CONTENT_EDITOR, full_name="Content Editor")


@pytest.fixture
def viewer_user(db):
    return make_user("viewer@example.com", VIEWER, full_name="Report Viewer")


@pytest.fixture
def plain_user(db):
    return make_user("staff.member@example.com", full_name="Staff Member")


@pytest.fixture
def admin_client(client, admin_user):
    client.force_login(admin_user)
    return client


@pytest.fixture
def roster(db):
    it = Department.objects.create(name="IT")
    hr = Department.objects.create(name="HR")
    return [
        Employee.objects.create(full_name="Nora Ahmed", email="nora@example.com", preferred_language="ar", department=it),
        Employee.objects.create(full_name="James Carter", email="james@example.com", preferred_language="en", department=it),
        Employee.objects.create(full_name="Layla Hassan", email="layla@example.com", preferred_language="ar", department=hr),
        Employee.objects.create(
            full_name="Former Person", email="former@example.com", employment_status=Employee.EmploymentStatus.INACTIVE
        ),
        Employee.objects.create(
            full_name="Bounced Person", email="bounced@example.com", email_status=Employee.EmailStatus.BOUNCED
        ),
    ]
