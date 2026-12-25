"""Making an approved course available: a general course, or a course for one employee with a single email."""

import pytest
from django.contrib.auth.models import Group
from django.urls import reverse

from apps.accounts.models import User
from apps.courses import learning, sharing
from apps.courses.models import Assignment, Course
from apps.courses.services import CourseError
from apps.outbox.models import OutboundEmail
from apps.people.models import Employee

from .test_course_learning import Draft, person

pytestmark = pytest.mark.django_db


@pytest.fixture
def admin():
    return User.objects.create_superuser(email="root@example.test", password="Long-enough-pass-1")


@pytest.fixture
def course(admin):
    draft = Draft(admin)
    draft.publish()
    return draft


def test_a_course_for_one_employee_sends_one_email_whatever_the_retries(admin, course):
    one = person("nadia")
    payload = {"person": one.pk, "required": True, "due_on": "", "note": "Please start this week", "key": "k-12345678"}
    first, made = sharing.assign_personal(admin, course.course.pk, payload)
    again, made_again = sharing.assign_personal(admin, course.course.pk, payload)
    assert made and not made_again and first.pk == again.pk
    assert OutboundEmail.objects.filter(kind="personal_course").count() == 1
    assignment = Assignment.objects.get(personal=True)
    assert list(assignment.members.values_list("employee_id", flat=True)) == [one.pk] and assignment.note == "Please start this week"


def test_the_email_is_checked_against_existing_accounts_only(admin, course):
    with pytest.raises(CourseError) as exc:
        sharing.assign_personal(admin, course.course.pk, {"email": "nobody@example.test", "key": "k-abcdefgh"})
    assert exc.value.code == "employee_unknown"
    assert not User.objects.filter(email="nobody@example.test").exists()  # no account is ever created
    with pytest.raises(CourseError):  # the Administrator is not an employee
        sharing.find_employee(email="root@example.test")


def test_a_personal_course_stays_private(admin, course, client):
    one, other = person("nadia"), person("omar")
    sharing.assign_personal(admin, course.course.pk, {"person": one.pk, "key": "k-private1"})
    with pytest.raises(CourseError) as exc:
        sharing.open_library(admin, course.course.pk, True)
    assert exc.value.code == "personal_private"
    client.force_login(other.user)
    assert client.get(reverse("learn:summary", args=[course.course.pk])).status_code == 404
    client.force_login(one.user)
    assert client.get(reverse("learn:summary", args=[course.course.pk]), follow=True).status_code == 200


def test_preview_shows_the_note_as_written_and_the_language_truth(admin, course):
    course.course.refresh_from_db()
    arabic = Course.objects.filter(pk=course.course.pk)
    one = person("sara", preferred_language="ar")
    found = sharing.preview(admin, course.course.pk, {"person": one.pk, "required": False, "note": "Your own words here"})
    assert "Your own words here" in found["html"] and found["language"] == "en" and found["preferred"] is False


def test_general_course_for_chosen_people_or_everyone(admin, course):
    a, b = person("ali"), person("huda")
    sharing.assign_general(admin, course.course.pk, {"people": [a.pk], "required": False})
    made = Assignment.objects.get(personal=False)
    assert not made.required and list(made.members.values_list("employee_id", flat=True)) == [a.pk]
    sharing.open_library(admin, course.course.pk, True)
    course.course.refresh_from_db()
    assert course.course.library_since is not None
    with pytest.raises(CourseError) as exc:
        sharing.assign_personal(admin, course.course.pk, {"person": b.pk, "key": "k-libopen1"})
    assert exc.value.code == "personal_library"


def test_share_api_needs_a_published_course(admin, client):
    from .test_course_learning import Draft as D

    unpublished = D(admin)
    client.force_login(admin)
    response = client.post(reverse("studio:api_share", args=[unpublished.course.pk]), {"action": "personal"}, content_type="application/json")
    assert response.status_code in (400, 404, 409)


def test_the_welcome_goes_out_once_per_account(settings):
    from django.core import mail as django_mail
    from django.core.cache import cache

    from apps.accounts.tasks import send_account_ready

    cache.clear()
    settings.EMAIL_TEST_MODE = True
    one = person("welcomed")
    send_account_ready(one.user.pk)
    send_account_ready(one.user.pk)
    cache.clear()
    send_account_ready(one.user.pk)
    assert len(django_mail.outbox) == 1


def test_people_who_began_move_to_a_new_version_only_when_someone_moves_them(admin, course, client):
    """The Studio's availability step says how many unfinished learners are on an earlier version and moves them on
    request (it was reachable only from the hidden training pages before 25 December 2026). Completed results stay."""
    import json

    from .test_course_learning import Taker, author  # noqa: F401
    from .test_course_learning import manager as training_manager

    halfway, finishing = person("halfway"), person("finisher")
    course.open()  # to everyone who works here now
    taker = Taker(client, halfway, course)
    taker.see(course.first)
    finisher = Taker(client, finishing, course)
    finisher.finish()
    done = finisher.enrollment
    course.change(course.text, {"html": "<p>Rewritten</p>"})
    course.publish()
    url = reverse("studio:api_share", args=[course.course.pk])
    manager = training_manager()
    client.force_login(manager)
    state = client.get(url).json()["share"]
    assert state["version"] == 2 and state["behind"] == 1  # the one who has not finished; the finisher is not counted
    moved = client.post(url, json.dumps({"action": "move"}), content_type="application/json").json()["share"]
    assert moved["behind"] == 0
    assert taker.enrollment.version.number == 2
    after = finisher.enrollment
    assert (after.version_id, after.completed_at, after.score) == (done.version_id, done.completed_at, done.score)


def test_only_someone_who_runs_training_can_move_people(admin, course, client):
    import json

    course.open()
    author = User.objects.create_user(email="writer@example.test", password="Long-enough-pass-1", full_name="Writer")
    author.groups.add(Group.objects.get(name="course_author"))
    Course.objects.filter(pk=course.course.pk).update(owner=author)
    client.force_login(author)
    response = client.post(reverse("studio:api_share", args=[course.course.pk]), json.dumps({"action": "move"}),
                           content_type="application/json")
    assert response.status_code in (403, 404)
