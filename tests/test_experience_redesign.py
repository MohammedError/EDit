"""The experience redesign of 23 December 2026 (docs/academy/redesign-implementation.md): one set of password rules
shared by the server and the pages, one language per screen, each course once on the home page, pictures that are never
empty, and component styles that do not leak. People and addresses are made up."""

import re
from pathlib import Path

import pytest
from django.urls import reverse

from apps.accounts import passwords
from apps.accounts.models import User
from apps.courses import covers, learning, sharing

from .test_course_learning import Draft, person

pytestmark = pytest.mark.django_db
STATIC = Path(__file__).resolve().parent.parent / "static" / "studio"


@pytest.fixture(autouse=True)
def _tasks_now(monkeypatch):
    """Account emails are sent by the worker; here they run at once, and the sending limits start empty."""
    from django.core.cache import cache

    from apps.accounts import tasks

    cache.clear()
    for name in ("send_verification", "send_account_exists", "send_account_ready", "send_password_reset", "send_password_changed"):
        task = getattr(tasks, name)
        monkeypatch.setattr(task, "delay", lambda *a, _t=task: _t.run(*a))


# ---- Password rules ----------------------------------------------------------------------------------------------

@pytest.mark.parametrize("password,missing", [
    ("Harbour7", []),
    ("harbour7", ["upper"]),
    ("HARBOUR7", ["lower"]),
    ("Harbourdusk", ["digit"]),
    ("Harb7", ["length"]),
    ("", ["length", "upper", "lower", "digit"]),
])
def test_the_rules_are_length_capital_small_and_digit(password, missing):
    assert passwords.problems(password) == missing


def test_no_symbol_is_required_and_eight_characters_are_enough():
    assert passwords.MIN_LENGTH == 8
    assert passwords.problems("Harbour7") == [] and passwords.problems("Harbou7") == ["length"]
    assert passwords.problems("Harbour-at-dusk7") == []  # a symbol is allowed, never required


def test_the_page_checks_the_same_rules_as_the_server(client):
    page = client.get(reverse("sign_up")).content.decode()
    field = re.search(r'class="field password" data-min="(\d+)"', page)
    assert field and int(field.group(1)) == passwords.MIN_LENGTH
    assert set(re.findall(r'data-rule="(\w+)"', page)) == {"length", "upper", "lower", "digit"}
    script = (STATIC / "js" / "signin.js").read_text(encoding="utf-8")
    assert "/[A-Z]/" in script and "/[a-z]/" in script and "/[0-9]/" in script and "dataset.min" in script


def test_sign_up_names_the_rule_a_password_misses_and_creates_nothing(client):
    response = client.post(reverse("sign_up"), {"full_name": "Sample Person", "email": "new.person@example.com",
                                                "password": "harbour-at-dusk-7"})
    assert response.status_code == 400 and "upper" in response.context["problems"]
    assert 'data-rule="upper" data-miss' in response.content.decode()
    assert not User.objects.filter(email="new.person@example.com").exists()


def test_sign_up_needs_one_password_field_only(client):
    response = client.post(reverse("sign_up"), {"full_name": "Sample Person", "email": "one.field@example.com",
                                                "password": "Harbour7dusk"})
    assert response.status_code == 302 and response["Location"] == reverse("sign_up_sent")
    assert 'name="password_again"' not in client.get(reverse("sign_up")).content.decode()


def test_a_second_copy_that_differs_is_still_refused(client):
    response = client.post(reverse("sign_up"), {"full_name": "Sample Person", "email": "two.fields@example.com",
                                                "password": "Harbour7dusk", "password_again": "Harbour7dawn"})
    assert response.status_code == 400 and response.context["problems"] == ["mismatch"]


def test_every_place_that_sets_a_password_uses_the_rules(settings):
    from django.contrib.auth.password_validation import get_default_password_validators

    assert [type(v).__name__ for v in get_default_password_validators()] == ["AcademyPasswordValidator"]


# ---- One language per screen and each course once -------------------------------------------------------------------

def test_a_course_not_begun_follows_the_interface_language():
    reader = person("lina", preferred_language="en")
    assert learning.wanted(reader) == "en"
    reader.reading_now = "ar"
    assert learning.wanted(reader) == "ar"


def test_the_learner_pages_read_the_interface_language(client, monkeypatch):
    from apps.courses import learn_views

    reader = person("lina", preferred_language="en")
    seen = {}

    def spy(request, begun, t):
        seen["now"] = request.employee.reading_now
        return []

    monkeypatch.setattr(learn_views, "_library", spy)
    client.force_login(reader.user)
    client.cookies["academy_language"] = "ar"
    assert client.get(reverse("learn:home")).status_code == 200
    assert seen["now"] == "ar"
    reader.refresh_from_db()
    assert reader.preferred_language == "en"  # read for the page, never saved


def test_the_course_in_progress_is_not_repeated_in_the_library(client):
    admin = User.objects.create_superuser(email="root@example.test", password="Long-enough-pass-1")
    draft = Draft(admin)
    draft.publish()
    sharing.open_library(admin, draft.course.pk, True)
    reader = person("omar")
    client.force_login(reader.user)
    client.get(reverse("learn:lesson", args=[draft.course.pk, draft.first]))
    home = client.get(reverse("learn:home"))
    assert home.context["focus"]["id"] == str(draft.course.pk)
    assert str(draft.course.pk) not in [row["id"] for row in home.context["library"]]
    assert home.content.decode().count(f'data-art-of="{draft.course.pk}"') == 1



def test_a_completed_course_is_not_repeated_in_the_library_and_a_finished_library_says_so(client):
    from django.utils import timezone

    from apps.courses.models import Enrollment
    from apps.courses.strings import AR

    admin = User.objects.create_superuser(email="root@example.test", password="Long-enough-pass-1")
    draft = Draft(admin)
    draft.publish()
    sharing.open_library(admin, draft.course.pk, True)
    reader = person("omar")
    client.force_login(reader.user)
    client.get(reverse("learn:lesson", args=[draft.course.pk, draft.first]))
    now = timezone.now()
    Enrollment.objects.filter(employee=reader, course=draft.course).update(completed_at=now, passed_at=now, score=100)
    home = client.get(reverse("learn:home"))
    assert str(draft.course.pk) not in [row["id"] for row in home.context["library"]]
    assert str(draft.course.pk) in [row["id"] for row in home.context["done"]]
    assert AR["lib_all_done"].split("\n")[0] in home.content.decode()

# ---- Pictures and styles ------------------------------------------------------------------------------------------

def test_a_picture_not_painted_yet_is_still_a_whole_composition():
    for name in covers.NAMES:
        bare = covers.svg(name, 0)
        assert bare.count('class="art-ghost"') == len(covers.ARTS[name][3])
        assert 'class="art-ghost"' not in covers.svg(name, 1)


def test_the_library_does_not_hide_pictures_until_scrolled():
    assert "animation-timeline: --sketch" not in (STATIC / "tokens.css").read_text(encoding="utf-8")


def test_list_numbers_belong_to_lesson_text_only():
    for sheet in ("learn.css", "tokens.css", "studio.css"):
        css = (STATIC / sheet).read_text(encoding="utf-8")
        assert "ol:not([class]) > li::before" not in css, sheet


def test_focus_rings_use_the_focus_token():
    for sheet in STATIC.glob("*.css"):
        assert "var(--outline-width) solid" not in sheet.read_text(encoding="utf-8"), sheet.name


def test_a_new_password_is_held_to_the_same_rules_on_the_server():
    from apps.accounts import recovery

    reader = person("sara")
    assert recovery.set_password(reader.user, "Harbouratdawn") == ["digit"]
    assert recovery.set_password(reader.user, "Harbour7dawn") == []
    reader.user.refresh_from_db()
    assert reader.user.check_password("Harbour7dawn")
