"""The final polish: light and dark themes, the unveiling of a finished painting, the lesson's small recognition and the
welcome back after a long time away. The ceremony itself is played in the browser (e2e/test_polish.py); here the rules
behind it: who sees what, what is kept, and that nothing else about a person's record moves."""

import datetime
import re
from pathlib import Path

import pytest
from django.urls import reverse
from django.utils import timezone

from apps.accounts.models import User
from apps.core.theme import COOKIE
from apps.courses.models import Enrollment
from apps.courses.strings import AR, EN

from .test_course_learning import Draft, Taker, author, draft, learner, live, person, taker  # noqa: F401

ROOT = Path(__file__).resolve().parent.parent


# ---- Themes -------------------------------------------------------------------------------------------------------

def test_every_page_shell_carries_the_theme_from_the_first_paint():
    for name in ("base.html", "courses/base.html", "courses/learner/base.html"):
        text = (ROOT / "templates" / name).read_text(encoding="utf-8")
        assert 'data-theme="{{ THEME|default:' in text and 'name="color-scheme" content="{{ THEME_SCHEME' in text, name
        assert "studio/js/theme.js" in text, name


def test_the_dark_palette_lives_in_the_tokens_and_falls_back_to_light():
    css = (ROOT / "static/studio/tokens.css").read_text(encoding="utf-8")
    assert ':root[data-theme="dark"]' in css and ':root[data-theme="light"]' in css
    assert "@supports (color: light-dark(#fff, #000))" in css
    for token in ("--paper", "--ink", "--navy", "--on-navy", "--attention", "--logo-dome"):
        assert re.search(rf"{token}: light-dark\(", css), token


def test_a_visitor_follows_the_device_until_they_choose(client, db):
    page = client.get(reverse("login")).content.decode()
    assert 'data-theme="system"' in page and 'content="light dark"' in page
    response = client.post(reverse("set_theme"), {"theme": "dark", "next": reverse("login")})
    assert response.status_code == 302 and response.cookies[COOKIE].value == "dark"
    page = client.get(reverse("login")).content.decode()
    assert 'data-theme="dark"' in page and '<meta name="color-scheme" content="dark">' in page


def test_a_choice_follows_the_account_to_another_device(client, db):
    reader = person("rana")
    client.force_login(reader.user)
    assert client.post(reverse("set_theme"), {"theme": "light"}, HTTP_ACCEPT="application/json").json() == {"theme": "light"}
    assert User.objects.get(pk=reader.user.pk).theme == "light"
    client.cookies.clear()
    client.force_login(reader.user)
    assert 'data-theme="light"' in client.get(reverse("learn:home")).content.decode()


def test_an_unknown_theme_is_the_device_setting_and_a_get_changes_nothing(client, db):
    assert client.get(reverse("set_theme")).status_code == 405
    response = client.post(reverse("set_theme"), {"theme": "neon", "next": "https://elsewhere.example/"})
    assert response.cookies[COOKIE].value == "system" and response["Location"] == "/"


def test_the_switch_is_offered_in_every_bar_and_on_the_account_page(client, db):
    reader = person("huda")
    client.force_login(reader.user)
    for url in (reverse("learn:home"), reverse("account")):
        page = client.get(url).content.decode()
        assert 'class="theme' in page and AR["theme_dark"] in page, url
    assert 'class="mark__dome"' in client.get(reverse("learn:home")).content.decode()  # the logo dome follows the theme


# ---- The unveiling -------------------------------------------------------------------------------------------------

def test_a_passed_course_waits_behind_the_veil_until_its_holder_unveils_it(taker):  # noqa: F811
    taker.finish()
    enrollment = taker.enrollment
    assert enrollment.passed_at and enrollment.unveiled_at is None
    summary = taker.url("summary")
    page = taker.client.get(summary).content.decode()
    assert "is-veiled" in page and 'class="unveil__veil"' in page and EN["unveil_go"] in page
    assert EN["l_passed_title"] in page  # the result is never behind the veil
    before = {f: getattr(enrollment, f) for f in ("score", "completed_at", "passed_at", "version_id")}
    response = taker.client.post(reverse("learn:unveil", args=[taker.draft.course.pk]), HTTP_ACCEPT="application/json")
    assert response.json() == {"unveiled": True}
    enrollment = Enrollment.objects.get(pk=enrollment.pk)
    assert enrollment.unveiled_at is not None and {f: getattr(enrollment, f) for f in before} == before
    first = enrollment.unveiled_at
    page = taker.client.get(summary).content.decode()
    assert "is-veiled" not in page and EN["unveil_again"] in page
    taker.client.post(reverse("learn:unveil", args=[taker.draft.course.pk]))  # once: a second press keeps the first date
    assert Enrollment.objects.get(pk=enrollment.pk).unveiled_at == first


def test_the_label_names_the_holder_and_the_place_in_their_collection(taker):  # noqa: F811
    taker.finish()
    page = taker.client.get(taker.url("summary")).content.decode()
    holder = taker.enrollment.certificates.get().holder_name
    assert EN["unveil_by"].replace("{name}", holder) in page
    assert EN["unveil_place"].replace("{ordinal}", EN["unveil_ordinals"].split()[0]) in page
    assert 'data-before="0.5"' in page  # a number the script can read, whatever the page language


def test_nothing_is_unveiled_before_the_course_is_passed(taker):  # noqa: F811
    taker.see(taker.draft.first)
    response = taker.client.post(reverse("learn:unveil", args=[taker.draft.course.pk]))
    assert response.status_code == 302 and taker.enrollment.unveiled_at is None
    assert "unveil__veil" not in taker.client.get(taker.url("summary")).content.decode()


def test_the_unveiling_sound_is_off_until_the_person_turns_it_on(taker):  # noqa: F811
    taker.finish()
    user = taker.employee.user
    assert user.celebration_sound is False
    assert "data-sound" not in taker.client.get(taker.url("summary")).content.decode()
    assert taker.client.post(reverse("set_sound"), {"sound": "on"}, HTTP_ACCEPT="application/json").json() == {"sound": True}
    assert "data-sound" in taker.client.get(taker.url("summary")).content.decode()
    taker.client.post(reverse("set_sound"), {})
    assert User.objects.get(pk=user.pk).celebration_sound is False


def test_the_sound_setting_needs_an_account(client, db):
    assert client.post(reverse("set_sound"), {"sound": "on"})["Location"].startswith(reverse("login"))


# ---- The lesson's recognition and the welcome back -----------------------------------------------------------------

def test_the_way_on_carries_the_course_painting_and_the_lesson_line(taker):  # noqa: F811
    page = taker.see(taker.draft.first)
    assert 'class="onward__art art"' in page and "data-painting" in page
    assert EN["l_lesson_grew"].split("\n")[0] in page


def test_back_after_thirty_days_the_home_welcomes_the_person_to_the_painting_they_left(taker):  # noqa: F811
    taker.see(taker.draft.first)
    taker.answer(taker.draft.question, ["b"])
    home = reverse("learn:home")
    name = taker.employee.first_name
    assert AR["greet_back"].replace("{name}", name) not in taker.client.get(home).content.decode()
    Enrollment.objects.filter(pk=taker.enrollment.pk).update(last_activity_at=timezone.now() - datetime.timedelta(days=31))
    page = taker.client.get(home).content.decode()
    assert AR["greet_back"].replace("{name}", name) in page and AR["back_line"].split("\n")[0] in page


@pytest.mark.parametrize("table", [AR, EN])
def test_the_new_words_carry_no_punctuation(table):
    keys = [k for k in table if k.startswith(("theme_", "unveil_", "sound_", "greet_back", "back_line", "l_lesson_grew"))]
    assert len(keys) >= 20
    for key in keys:
        assert not re.search(r"[.,:;!?\"'()\-–—…«»،؛؟]", table[key].replace("{name}", "").replace("{ordinal}", "").replace("{n}", "")), key


# ---- What the independent code review asked to be held by tests ----------------------------------------------------

def test_the_new_actions_refuse_a_post_without_its_csrf_token(taker):  # noqa: F811
    from django.test import Client

    taker.finish()
    strict = Client(enforce_csrf_checks=True)
    strict.force_login(taker.employee.user)
    for url, data in ((reverse("set_theme"), {"theme": "dark"}), (reverse("set_sound"), {"sound": "on"}),
                      (reverse("learn:unveil", args=[taker.draft.course.pk]), {})):
        assert strict.post(url, data).status_code == 403, url
    assert taker.enrollment.unveiled_at is None


def test_no_one_unveils_another_persons_painting(client, taker):  # noqa: F811
    taker.finish()
    other = person("salem")
    client.force_login(other.user)
    response = client.post(reverse("learn:unveil", args=[taker.draft.course.pk]), HTTP_ACCEPT="application/json")
    assert response.status_code in (200, 302) and response.json() == {"unveiled": False}
    assert taker.enrollment.unveiled_at is None


def test_the_new_columns_keep_a_database_default_so_a_rollback_keeps_working():
    from apps.courses.models import Enrollment as E

    fields = {f.name: f for f in User._meta.get_fields()}
    plain = lambda d: getattr(d, "value", d)  # noqa: E731 (a Value expression or the plain default, by Django version)
    assert plain(fields["theme"].db_default) == "system" and plain(fields["celebration_sound"].db_default) is False
    assert E._meta.get_field("unveiled_at").null


def test_the_device_setting_chosen_on_the_account_holds_on_every_device(client, db):
    reader = person("amal")
    client.force_login(reader.user)
    client.cookies[COOKIE] = "dark"  # what this device was set to before
    client.post(reverse("set_theme"), {"theme": "system"})
    other = type(client)()
    other.force_login(reader.user)
    other.cookies[COOKIE] = "dark"
    assert 'data-theme="system"' in other.get(reverse("learn:home")).content.decode()


def test_reading_a_lesson_again_ends_the_welcome_back(taker):  # noqa: F811
    taker.see(taker.draft.first)
    Enrollment.objects.filter(pk=taker.enrollment.pk).update(last_activity_at=timezone.now() - datetime.timedelta(days=40))
    taker.see(taker.draft.first)  # a visit, no answer
    assert AR["greet_back"].replace("{name}", taker.employee.first_name) not in taker.client.get(reverse("learn:home")).content.decode()
