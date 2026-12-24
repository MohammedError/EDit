"""The one Administrator: invitation, own username, own sign-in page, own recovery. Addresses are made up."""

import re
from datetime import timedelta

import pytest
from django.core import mail
from django.core.management import call_command
from django.urls import reverse
from django.utils import timezone

from apps.accounts import administrator, tasks
from apps.accounts.models import AdminLink, User

pytestmark = pytest.mark.django_db
STRONG = "A calm harbour at dusk 4719"  # meets the password rules: 8 or more with a capital, a small letter and a digit
ADMIN_EMAIL = "office.admin@example.org"


@pytest.fixture(autouse=True)
def _inline(monkeypatch):
    from django.core.cache import cache

    cache.clear()
    monkeypatch.setattr(tasks.send_admin_code_later, "delay", lambda *a: tasks.send_admin_code_later.run(*a))
    monkeypatch.setattr(tasks.send_admin_notice, "delay", lambda *a: tasks.send_admin_notice.run(*a))


@pytest.fixture
def the_admin(db):
    return User.objects.create_superuser("old.admin@example.org", "an old long passphrase 1234", full_name="Administrator")


def link_in(message):
    return re.search(r"/administrator/activate/([^/\s]+)/", message.body).group(1)


def invite():
    call_command("invite_administrator", "--email", ADMIN_EMAIL)
    return link_in(mail.outbox[-1])


def test_the_invitation_goes_to_the_new_address_only_and_carries_no_password(the_admin):
    token = invite()
    message = mail.outbox[-1]
    assert message.to == [ADMIN_EMAIL] and not message.cc and not message.bcc
    the_admin.refresh_from_db()
    assert the_admin.email == ADMIN_EMAIL and User.objects.filter(is_superuser=True).count() == 1
    assert "an old long passphrase" not in message.body  # no password of any kind travels by email
    assert not AdminLink.objects.filter(token_hash=token).exists()  # only the hash is stored


def test_inviting_needs_an_existing_administrator_and_never_makes_one(db):
    User.objects.create_user("someone@example.org", STRONG)
    with pytest.raises(Exception):
        call_command("invite_administrator", "--email", ADMIN_EMAIL)
    assert not User.objects.filter(is_superuser=True).exists() and not mail.outbox


def test_opening_the_link_changes_nothing_and_submitting_it_works_once(client, the_admin):
    token = invite()
    url = reverse("admin_activate", args=[token])
    page = client.get(url)
    assert page.status_code == 200 and page["Referrer-Policy"] == "same-origin" and "no-store" in page["Cache-Control"]
    assert client.get(url).status_code == 200  # still valid after being opened twice
    response = client.post(url, {"username": "eves.admin", "password": STRONG, "password_again": STRONG})
    assert response.status_code == 302 and "done=activated" in response["Location"]
    the_admin.refresh_from_db()
    assert the_admin.admin_username == "eves.admin" and the_admin.check_password(STRONG)
    again = client.post(url, {"username": "other.name", "password": STRONG + "x", "password_again": STRONG + "x"})
    assert again.status_code == 400
    the_admin.refresh_from_db()
    assert the_admin.admin_username == "eves.admin"
    from apps.courses.mail import COPY

    notices = {COPY["admin_activated"][lang]["subject"] for lang in ("ar", "en")}
    assert [m.to for m in mail.outbox if m.subject in notices] == [[ADMIN_EMAIL]]  # one security notice


def test_a_newer_link_cancels_the_older_one_and_links_expire(client, the_admin):
    first = invite()
    second = invite()
    assert client.get(reverse("admin_activate", args=[first])).context["state"] == "used"
    AdminLink.objects.update(expires_at=timezone.now() - timedelta(seconds=1))
    assert client.get(reverse("admin_activate", args=[second])).context["state"] == "expired"


@pytest.mark.parametrize("username,password,again,error", [
    ("ab", STRONG, STRONG, "username_format"),
    ("has space", STRONG, STRONG, "username_format"),
    ("eves.admin", "short", "short", "length"),  # each rule it misses is named
    ("eves.admin", STRONG, STRONG + "!", "password_mismatch"),
])
def test_bad_choices_are_refused_and_keep_the_link(client, the_admin, username, password, again, error):
    token = invite()
    response = client.post(reverse("admin_activate", args=[token]), {"username": username, "password": password, "password_again": again})
    assert response.status_code == 200 and error in response.context["errors"]
    assert administrator.check(token)[0] == "ok"


def activated(client, the_admin):
    token = invite()
    client.post(reverse("admin_activate", args=[token]), {"username": "eves.admin", "password": STRONG, "password_again": STRONG})
    client.logout()


def test_the_administrator_signs_in_with_the_username_on_their_own_page_only(client, the_admin):
    activated(client, the_admin)
    response = client.post(reverse("admin_sign_in"), {"username": "eves.admin", "password": STRONG})
    assert response.status_code == 302 and response["Location"] == reverse("home")
    client.logout()
    # The employee page refuses the Administrator, by address or by username.
    for name in (ADMIN_EMAIL, "eves.admin"):
        assert client.post(reverse("login"), {"username": name, "password": STRONG}).status_code == 200
        assert "_auth_user_id" not in client.session


def test_employees_cannot_use_the_administrator_page(client, the_admin):
    User.objects.create_user("staff.person@example.org", STRONG, full_name="Staff Person")
    response = client.post(reverse("admin_sign_in"), {"username": "staff.person@example.org", "password": STRONG})
    assert response.status_code == 200 and response.context["problem"] and "_auth_user_id" not in client.session
    assert client.post(reverse("login"), {"username": "staff.person@example.org", "password": STRONG}).status_code == 302


def test_recovery_answers_the_same_and_resets_only_the_password(client, the_admin):
    activated(client, the_admin)
    sent = len(mail.outbox)
    unknown = client.post(reverse("admin_recover"), {"identifier": "nobody"})
    assert unknown["Location"] == reverse("admin_recover_sent") and len(mail.outbox) == sent
    known = client.post(reverse("admin_recover"), {"identifier": "EVES.ADMIN"})
    assert known["Location"] == reverse("admin_recover_sent") and len(mail.outbox) == sent + 1
    message = mail.outbox[-1]
    # A code and no link: the mail provider sends links through its click tracker, which can fail.
    assert not re.findall(r"https?://", message.body) and not re.findall(r'href="https?://', message.alternatives[0][0])
    code = re.search(r"^(\d{6})$", message.body, re.M).group(1)
    new = STRONG + " renewed"
    assert client.post(reverse("admin_recover_sent"), {"code": "000000" if code != "000000" else "111111", "password": new}).status_code == 400
    response = client.post(reverse("admin_recover_sent"), {"code": " ".join([code[:3], code[3:]]), "password": new})
    assert response.status_code == 302 and "done=reset" in response["Location"]
    the_admin.refresh_from_db()
    assert the_admin.admin_username == "eves.admin" and the_admin.check_password(new)
    assert client.post(reverse("admin_recover_sent"), {"code": code, "password": STRONG + " third"}).status_code == 400  # once
    # The employee recovery still never serves the Administrator.
    client.post(reverse("password_reset"), {"email": ADMIN_EMAIL})
    assert not any("/password/new/" in m.body for m in mail.outbox)


def test_only_the_administrator_can_hold_an_administrator_username(db):
    from django.core.exceptions import ValidationError

    person = User.objects.create_user("plain@example.org", STRONG)
    person.admin_username = "sneaky"
    with pytest.raises(ValidationError):
        person.save()


def test_sign_in_links_are_not_offered_while_the_earlier_portal_is_off(client, settings):
    settings.LEGACY_EMPLOYEE_PORTAL = False
    for path in (reverse("sign_in"), reverse("sign_in_sent"), reverse("magic_link", args=["x" * 20])):
        response = client.get(path)
        assert response.status_code == 302 and response["Location"] == reverse("login")
    assert "/sign-in/" not in client.get(reverse("login")).content.decode()


@pytest.mark.django_db
def test_activation_form_passes_the_csrf_check_a_browser_makes(client, settings):
    """A real browser posts with an Origin header; the page's referrer policy must not turn it into "null"."""
    from django.test import Client

    settings.CSRF_TRUSTED_ORIGINS = ["https://academy.example"]
    settings.ALLOWED_HOSTS = ["*"]
    browser = Client(enforce_csrf_checks=True)
    page = browser.get("/administrator/sign-in/", secure=True, HTTP_HOST="academy.example")
    assert page["Referrer-Policy"] != "no-referrer"
    token = page.cookies["csrftoken"].value if "csrftoken" in page.cookies else browser.cookies["csrftoken"].value
    posted = browser.post("/administrator/sign-in/", {"csrfmiddlewaretoken": token, "username": "x", "password": "y"},
                          secure=True, HTTP_HOST="academy.example", HTTP_ORIGIN="https://academy.example")
    assert posted.status_code != 403


def test_recovery_codes_stop_after_five_wrong_tries(client, the_admin):
    from apps.accounts import codes

    activated(client, the_admin)
    client.post(reverse("admin_recover"), {"identifier": ADMIN_EMAIL})
    code = re.search(r"^(\d{6})$", mail.outbox[-1].body, re.M).group(1)
    wrong = "000000" if code != "000000" else "111111"
    for _ in range(codes.ATTEMPTS):
        client.post(reverse("admin_recover_sent"), {"code": wrong, "password": STRONG + " new"})
    assert client.post(reverse("admin_recover_sent"), {"code": code, "password": STRONG + " new"}).status_code == 400
    the_admin.refresh_from_db()
    assert not the_admin.check_password(STRONG + " new")
