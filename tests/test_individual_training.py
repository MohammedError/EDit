"""Training for one employee: identified first, written with the same editor, reviewed and sent once, private to that
person, and waiting for someone who has not registered yet. People and addresses are made up."""

import pytest
from django.contrib.auth.models import Group
from django.urls import reverse

from apps.accounts.models import User
from apps.courses import individual, learning, sharing
from apps.courses.models import Assignment, Course
from apps.courses.services import CourseError
from apps.outbox.models import OutboundEmail
from apps.people.models import Employee

from .test_course_learning import Draft, person

pytestmark = pytest.mark.django_db


@pytest.fixture
def admin():
    return User.objects.create_superuser(email="root@example.test", password="Long-enough-pass-1")


def written(admin, name="Nadia Test", email="nadia@example.test"):
    """A training started from the new section and written with the usual editor (the test Draft adds its lessons)."""
    course = individual.start(admin, name, email, "en")
    draft = Draft.__new__(Draft)
    draft.author, draft.course = admin, course
    draft.do("course.update", revision=course.details_revision, data={"title": "Handling client files", "goal": "Goal", "language": "en", "pass_mark": 60})
    draft.first, draft.second = draft.lesson("First"), draft.lesson("Second")
    draft.text = draft.block(draft.first, "text", {"html": "<p>Body</p>"})
    draft.block(draft.second, "text", {"html": "<p>More</p>"})
    draft.publish()
    course.refresh_from_db()
    return course


def test_the_section_starts_a_draft_for_the_named_employee(admin, client):
    client.force_login(admin)
    page = client.get(reverse("studio:individual"))
    assert page.status_code == 200
    response = client.post(reverse("studio:individual"), {"name": "  Nadia   Test ", "email": " Nadia@Example.test "})
    course = Course.objects.get(recipient_email="nadia@example.test")
    assert response.status_code == 302 and response["Location"].startswith(reverse("studio:editor", args=[course.pk]))
    assert course.recipient_name == "Nadia Test" and course.title.endswith("Nadia Test")
    assert not Employee.objects.filter(email__iexact="nadia@example.test").exists()  # nothing is created for the person yet


@pytest.mark.parametrize("name,email,code", [("", "a@example.test", "recipient_name"), ("Nadia", "not-an-email", "recipient_email"),
                                              ("Root", "root@example.test", "recipient_administrator")])
def test_step_one_refuses_what_cannot_be_a_training_for_one_employee(admin, name, email, code):
    with pytest.raises(CourseError) as exc:
        individual.start(admin, name, email, "en")
    assert exc.value.code == code


def test_an_employee_switched_off_by_the_company_is_refused(admin):
    Employee.objects.create(full_name="Gone", email="gone@example.test", employment_status=Employee.EmploymentStatus.INACTIVE)
    with pytest.raises(CourseError) as exc:
        individual.start(admin, "Gone", "gone@example.test", "en")
    assert exc.value.code == "recipient_switched_off"


def test_only_administrators_reach_the_section(client):
    reader = person("omar")
    client.force_login(reader.user)
    assert client.get(reverse("studio:individual")).status_code in (302, 403)
    assert client.post(reverse("studio:individual"), {"name": "X", "email": "x@example.test"}).status_code in (302, 403)
    assert not Course.objects.exists()


def test_sending_to_someone_with_an_account_uses_that_account_once(admin):
    nadia = person("nadia")
    course = written(admin, "Nadia", nadia.email)
    email, created = sharing.assign_personal(admin, course.pk, {"key": "k-individual1"})
    again, created_again = sharing.assign_personal(admin, course.pk, {"key": "k-individual1"})
    assert created and not created_again and email.pk == again.pk
    assert email.to_email == nadia.user.email and email.person_id == nadia.pk
    with pytest.raises(CourseError) as exc:  # a second send with a new key is refused, not duplicated
        sharing.assign_personal(admin, course.pk, {"key": "k-individual2"})
    assert exc.value.code == "already_sent"
    assert Assignment.objects.filter(course=course, personal=True).count() == 1
    assert Employee.objects.filter(email__iexact=nadia.email).count() == 1


def test_the_training_never_opens_to_everyone(admin):
    course = written(admin)
    for call in (lambda: sharing.open_library(admin, course.pk, True),
                 lambda: sharing.assign_general(admin, course.pk, {"everyone": True})):
        with pytest.raises(CourseError) as exc:
            call()
        assert exc.value.code == "personal_private"


def test_someone_without_an_account_gets_the_training_after_registering(admin, client, monkeypatch):
    from apps.accounts import registration, tasks

    for name in ("send_verification", "send_account_exists", "send_account_ready"):
        task = getattr(tasks, name)
        monkeypatch.setattr(task, "delay", lambda *a, _t=task: _t.run(*a))
    course = written(admin, "Layla", "layla@example.test")
    email, created = sharing.assign_personal(admin, course.pk, {"key": "k-individual3"})
    record = Employee.objects.get(email__iexact="layla@example.test")
    assert created and email.to_email == "layla@example.test" and record.user is None  # a company record, no account
    assert not User.objects.filter(email__iexact="layla@example.test").exists()
    outcome, _ = registration.register("layla@example.test", "Harbour7dusk", "en", ip="127.0.0.1", full_name="Layla")
    user = User.objects.get(email__iexact="layla@example.test")
    assert not user.is_active  # nothing opens before the address is proved
    from django.core import mail as outbox
    import re
    code = re.search(r"^(\d{6})$", outbox.outbox[-1].body, re.M).group(1)  # the email carries a code, not a link
    assert client.post(reverse("sign_up_sent"), {"email": "layla@example.test", "code": code}).status_code == 302
    record.refresh_from_db()
    assert record.user_id == user.pk
    home = client.get(reverse("learn:home"))
    assert home.context["focus"]["id"] == str(course.pk)  # the training waits first on the home page
    assert str(course.pk) not in [row["id"] for row in home.context["library"]]


def test_another_employee_cannot_open_the_training(admin, client):
    nadia, omar = person("nadia"), person("omar")
    course = written(admin, "Nadia", nadia.email)
    sharing.assign_personal(admin, course.pk, {"key": "k-individual4"})
    client.force_login(omar.user)
    for url in (reverse("learn:course", args=[course.pk]), reverse("learn:summary", args=[course.pk])):
        assert client.get(url).status_code == 404
    assert "Handling client files" not in client.get(reverse("learn:home")).content.decode()
    client.force_login(nadia.user)
    assert client.get(reverse("learn:course", args=[course.pk])).status_code == 200


def test_the_review_knows_who_it_is_for(admin, client):
    nadia = person("nadia")
    course = written(admin, "Nadia", nadia.email)
    client.force_login(admin)
    share = client.get(reverse("studio:api_share", args=[course.pk])).json()["share"]
    assert share["recipient"] == {"name": "Nadia", "email": nadia.email, "account": True, "language": nadia.preferred_language}
    preview = client.post(reverse("studio:api_share", args=[course.pk]), {"action": "preview"}, content_type="application/json").json()
    assert "Handling client files" in preview["preview"]["html"]


def test_the_home_page_of_someone_with_a_course_for_them_alone_works(admin, client):
    """The home page used to fail (500) for anyone who had a course sent to them alone: its reason had no wording."""
    nadia = person("nadia")
    course = written(admin, "Nadia", nadia.email)
    sharing.assign_personal(admin, course.pk, {"key": "k-individual5"})
    client.force_login(nadia.user)
    home = client.get(reverse("learn:home"))
    assert home.status_code == 200 and home.context["focus"]["id"] == str(course.pk)
    from apps.courses.models import AssignmentMember
    from apps.courses.training_views import why
    AssignmentMember.objects.filter(employee=nadia).update(reason=[["people", ""], ["unknown_kind", "x"]])  # older rows
    assert client.get(reverse("learn:home")).status_code == 200
