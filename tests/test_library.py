"""The course library (self enrolment) and the language switch. People and addresses are made up."""

import io

import pytest
from django.contrib.auth.models import Group
from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse

from apps.accounts.models import User
from apps.courses import learning, services
from apps.courses.models import Enrollment
from apps.people.models import Employee

pytestmark = pytest.mark.django_db


@pytest.fixture(autouse=True)
def _fresh():
    cache.clear()


@pytest.fixture
def admin(db):
    return User.objects.create_superuser(email="admin@example.test", password="Admin-pass-12345", full_name="Administrator")


@pytest.fixture
def author(db):
    user = User.objects.create_user(email="author@example.test", password="Author-pass-12345", full_name="Author")
    user.groups.add(Group.objects.get(name="course_author"))
    return user


@pytest.fixture
def employee(db):
    user = User.objects.create_user(email="reader@example.test", password="Reader-pass-12345", full_name="Reader")
    return Employee.objects.create(full_name="Reader", email=user.email, user=user, source=Employee.Source.ACADEMY, preferred_language="en")


def course(author, title="Library course", publish=True):
    made = services.create_course(author, title, "en")
    services.apply(author, made.pk, "course.update", {"revision": 0, "data": {"title": title, "goal": "Goal", "summary": "About it"}})
    lesson = services.apply(author, made.pk, "lesson.add", {"title": "First"})["focus"]["id"]
    block = services.apply(author, made.pk, "block.add", {"lesson": lesson, "kind": "text"})["focus"]["id"]
    from apps.courses.models import Block

    services.apply(author, made.pk, "block.update", {"id": block, "revision": Block.objects.get(pk=block).revision, "data": {"html": "<p>Words</p>"}})
    made.refresh_from_db()
    if publish:
        services.publish(author, made.pk, made.revision)
    return made


# ---- The library --------------------------------------------------------------------------------------------------

def test_a_published_course_reaches_employees_only_once_the_administrator_opens_it(client, admin, author, employee):
    c = course(author)
    client.force_login(employee.user)
    assert client.get(reverse("learn:course", args=[c.pk])).status_code == 404  # published but not opened
    assert c.title not in client.get(reverse("learn:home")).content.decode()
    client.force_login(admin)
    assert client.post(reverse("assignments:library", args=[c.pk]), {"open": "1"}).status_code == 302
    client.force_login(employee.user)
    home = client.get(reverse("learn:home")).content.decode()
    assert c.title in home and 'id="library"' in home
    page = client.get(reverse("learn:course", args=[c.pk])).content.decode()
    assert reverse("learn:enrol", args=[c.pk]) in page and not Enrollment.objects.exists()  # looking is not enrolling


def test_enrolling_is_explicit_happens_once_and_completes_nothing(client, admin, author, employee):
    c = course(author)
    learning.set_library(admin, c.pk, True)
    client.force_login(employee.user)
    first = client.post(reverse("learn:enrol", args=[c.pk]))
    assert first.status_code == 302 and "/learn/" in first.url
    client.post(reverse("learn:enrol", args=[c.pk]))
    assert Enrollment.objects.filter(employee=employee, course=c).count() == 1
    enrollment = Enrollment.objects.get()
    assert enrollment.assignment is None and enrollment.completed_at is None and enrollment.passed_at is None


def test_drafts_never_reach_the_library_and_only_the_administrator_opens_it(client, admin, author, employee):
    draft = course(author, "Draft course", publish=False)
    with pytest.raises(Exception):
        learning.set_library(admin, draft.pk, True)
    live = course(author, "Live course")
    manager = User.objects.create_user(email="manager@example.test", password="Manager-pass-12345")
    manager.groups.add(Group.objects.get(name="campaign_admin"))
    for user in (author, manager, employee.user):
        client.force_login(user)
        assert client.post(reverse("assignments:library", args=[live.pk]), {"open": "1"}).status_code == 403
    live.refresh_from_db()
    assert live.library_since is None


def test_closing_the_library_keeps_people_who_enrolled(client, admin, author, employee):
    c = course(author)
    learning.set_library(admin, c.pk, True)
    learning.enrol(employee, c.pk)
    learning.set_library(admin, c.pk, False)
    client.force_login(employee.user)
    assert client.get(reverse("learn:course", args=[c.pk])).status_code == 200


def test_switching_language_also_moves_the_employee_record(client, employee):
    employee.preferred_language = "ar"
    employee.save(update_fields=["preferred_language"])
    client.force_login(employee.user)
    client.post(reverse("set_language"), {"language": "en", "next": "/learn/"})
    employee.refresh_from_db()
    employee.user.refresh_from_db()
    assert employee.preferred_language == "en" and employee.user.preferred_language == "en"
