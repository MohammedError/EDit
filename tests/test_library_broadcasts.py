"""The course library (self enrolment) and broadcasts to a list of addresses. People and addresses are made up."""

import io

import pytest
from django.contrib.auth.models import Group
from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse

from apps.accounts.models import User
from apps.courses import learning, services
from apps.courses.models import Enrollment
from apps.mailings import broadcasts
from apps.mailings.models import Broadcast, BroadcastAddress
from apps.mailings.welcome import WELCOME
from apps.outbox import tasks
from apps.outbox.models import OutboundEmail
from apps.people.models import Employee

pytestmark = pytest.mark.django_db
S = OutboundEmail.Status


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


# ---- Broadcasts: the list -------------------------------------------------------------------------------------------

def test_addresses_are_read_from_any_paste_and_from_csv_with_repeats_and_errors_reported():
    found = broadcasts.read("one@gmail.com, two@outlook.com; three@example.org\nSara Ahmed <sara@example.org>\nnot-an-address\nONE@gmail.com four@example.org five@example.org")
    addresses = [a for a, _ in found["valid"]]
    assert addresses == ["one@gmail.com", "two@outlook.com", "three@example.org", "sara@example.org", "four@example.org", "five@example.org"]
    assert ("sara@example.org", "Sara Ahmed") in found["valid"] and found["invalid"] == ["not-an-address"] and found["repeated"] == 1
    upload = SimpleUploadedFile("list.csv", "email,name\nlina@example.com,Lina\nbad-address,X\nlina@example.com,Again\n".encode(), content_type="text/csv")
    found = broadcasts.read("", upload)
    assert found["valid"] == [("lina@example.com", "Lina")] and found["invalid"] and found["repeated"] == 1


def test_only_the_administrator_reaches_broadcasts(client, admin, author, employee):
    b = Broadcast.objects.create(created_by=admin, **WELCOME)
    manager = User.objects.create_user(email="manager@example.test", password="Manager-pass-12345")
    manager.groups.add(Group.objects.get(name="campaign_admin"))
    for user in (author, manager, employee.user):
        client.force_login(user)
        for url in (reverse("mailings:broadcasts"), reverse("mailings:broadcast", args=[b.pk]), reverse("mailings:broadcast_status", args=[b.pk])):
            assert client.get(url).status_code == 403
    client.force_login(admin)
    assert client.get(reverse("mailings:broadcast", args=[b.pk])).status_code == 200
    assert client.get(reverse("mailings:broadcast_look", args=[b.pk])).status_code == 200


def welcome_with(admin, *addresses):
    b = Broadcast.objects.create(created_by=admin, **WELCOME)
    broadcasts.add(b, broadcasts.read("\n".join(addresses)), admin)
    return b


def test_nothing_goes_out_until_the_exact_number_is_confirmed(admin, settings):
    settings.EMAIL_TEST_MODE = True
    b = welcome_with(admin, "a@example.org", "b@example.org")
    with pytest.raises(broadcasts.BroadcastError) as caught:
        broadcasts.confirm(b.pk, admin, count=3)
    assert caught.value.code == "count_changed" and not OutboundEmail.objects.exists()


def test_each_address_gets_one_private_copy_and_never_two(admin, settings, mailoutbox, django_capture_on_commit_callbacks, monkeypatch):
    settings.EMAIL_TEST_MODE = True
    monkeypatch.setattr(tasks.deliver, "apply_async", lambda *a, **k: None)
    b = welcome_with(admin, "Lina <lina@example.org>", "omar@example.org", "noor@example.org")
    with django_capture_on_commit_callbacks(execute=True):
        broadcasts.confirm(b.pk, admin, count=3)
    assert OutboundEmail.objects.filter(kind="broadcast").count() == 3
    broadcasts.hand_over(b.pk)  # again, as after a restart
    assert OutboundEmail.objects.filter(kind="broadcast").count() == 3
    for pk in OutboundEmail.objects.filter(kind="broadcast").values_list("pk", flat=True):
        assert tasks.deliver_now(pk) == S.ACCEPTED
        assert tasks.deliver_now(pk) == "skipped"
    assert len(mailoutbox) == 3
    for message in mailoutbox:
        assert len(message.to) == 1 and not message.cc and not message.bcc  # nobody sees another address
    lina = next(m for m in mailoutbox if m.to == ["lina@example.org"])
    assert "Lina" in lina.body and "Create your account" in lina.body and "أنشئ حسابك" in lina.body
    b.refresh_from_db()
    assert b.status == Broadcast.Status.DONE


def test_pausing_holds_what_waits_and_the_daily_share_is_respected(admin, settings, mailoutbox, django_capture_on_commit_callbacks, monkeypatch):
    settings.EMAIL_TEST_MODE = True
    settings.BROADCAST_DAILY_LIMIT = 1
    later = []
    monkeypatch.setattr(tasks.deliver, "apply_async", lambda args, countdown=0, **k: later.append(countdown))
    b = welcome_with(admin, "one@example.org", "two@example.org", "three@example.org")
    with django_capture_on_commit_callbacks(execute=True):
        broadcasts.confirm(b.pk, admin, count=3)
    ids = list(OutboundEmail.objects.filter(kind="broadcast").order_by("pk").values_list("pk", flat=True))
    assert tasks.deliver_now(ids[0]) == S.ACCEPTED
    assert tasks.deliver_now(ids[1]) == S.QUEUED  # the daily share is used up: it waits and carries on by itself
    held = OutboundEmail.objects.get(pk=ids[1])
    assert held.last_error == "quota" and held.attempts == 0 and later and later[-1] >= 600
    b.refresh_from_db()
    broadcasts.pause(b, admin)
    settings.BROADCAST_DAILY_LIMIT = 100
    assert tasks.deliver_now(ids[2]) == S.QUEUED and OutboundEmail.objects.get(pk=ids[2]).last_error == "paused"
    b.refresh_from_db()
    broadcasts.resume(b, admin)
    for pk in ids[1:]:
        assert tasks.deliver_now(pk) == S.ACCEPTED
    assert len(mailoutbox) == 3


def test_addresses_outside_the_trial_list_wait_for_the_launch_approval(admin, settings):
    settings.EMAIL_TEST_MODE = False
    settings.EMAIL_PILOT_RECIPIENTS = ["pilot@example.org"]
    settings.EMAIL_ALLOW_ALL_RECIPIENTS = False
    b = welcome_with(admin, "pilot@example.org", "someone@example.org")
    assert "pilot" in broadcasts.problems(b)
    with pytest.raises(broadcasts.BroadcastError):
        broadcasts.confirm(b.pk, admin, count=2)
    BroadcastAddress.objects.filter(email="someone@example.org").delete()
    assert "pilot" not in broadcasts.problems(b)


def test_the_welcome_message_is_written_without_punctuation_in_both_languages():
    import re

    banned = re.compile("[.,:;!?\u060c\u061b\u061f()\"'\u00ab\u00bb\u2013\u2014/-]|[\u064b-\u0652]")
    for key, value in WELCOME.items():
        if key not in ("language", "action"):
            assert not banned.search(value), key


def test_switching_language_also_moves_the_employee_record(client, employee):
    employee.preferred_language = "ar"
    employee.save(update_fields=["preferred_language"])
    client.force_login(employee.user)
    client.post(reverse("set_language"), {"language": "en", "next": "/learn/"})
    employee.refresh_from_db()
    employee.user.refresh_from_db()
    assert employee.preferred_language == "en" and employee.user.preferred_language == "en"


def test_the_preview_frames_are_allowed_inside_our_own_editor_only(client, admin):
    b = Broadcast.objects.create(created_by=admin, **WELCOME)
    client.force_login(admin)
    response = client.get(reverse("mailings:broadcast_look", args=[b.pk]))
    policy = response["Content-Security-Policy"]
    assert "frame-ancestors 'self'" in policy and "frame-ancestors 'none'" not in policy and "script-src" not in policy
    assert response["X-Frame-Options"] == "SAMEORIGIN"


def test_the_sending_ring_draws_with_plain_numbers_in_both_languages(client, admin, settings, django_capture_on_commit_callbacks, monkeypatch):
    settings.EMAIL_TEST_MODE = True
    monkeypatch.setattr(tasks.deliver, "apply_async", lambda *a, **k: None)
    b = welcome_with(admin, "a@example.org", "b@example.org", "c@example.org")
    with django_capture_on_commit_callbacks(execute=True):
        broadcasts.confirm(b.pk, admin, count=3)
    tasks.deliver_now(OutboundEmail.objects.filter(kind="broadcast").first().pk)
    client.force_login(admin)
    for language in ("ar", "en"):
        client.post(reverse("set_language"), {"language": language, "next": "/"})
        page = client.get(reverse("mailings:broadcast_status", args=[b.pk])).content.decode()
        assert 'stroke-dasharray="33.33 100"' in page, language
