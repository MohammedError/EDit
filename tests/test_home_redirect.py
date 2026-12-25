"""The home page welcomes a signed-out visitor on the address they came through (apps/core/views.welcome), with the way
to join and to sign in, and says nothing about any employee."""

from django.urls import reverse


def test_signed_out_home_is_the_welcome_on_the_same_address(client, settings, db):
    settings.LEGACY_EMPLOYEE_PORTAL = False
    settings.AWARENESS_FRONTEND_URL = "/accounts/login/"
    response = client.get("/", HTTP_HOST="testserver")
    page = response.content.decode()
    assert response.status_code == 200
    assert f'href="{reverse("sign_up")}"' in page and f'href="{reverse("login")}"' in page
    assert "@" not in page.split("<body", 1)[1]  # no address of anyone


def test_welcome_names_the_academy_once_in_its_title(client, settings, db):
    settings.LEGACY_EMPLOYEE_PORTAL = False
    page = client.get("/", HTTP_HOST="testserver").content.decode()
    title = page.split("<title>", 1)[1].split("</title>", 1)[0].strip()
    assert title == "أكاديمية فنون حواء"
