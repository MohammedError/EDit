"""With the earlier employee portal retired, its pages send people to the awareness experience."""

import pytest

from tests.conftest import make_user

pytestmark = pytest.mark.django_db


@pytest.fixture(autouse=True)
def retired(settings):
    settings.LEGACY_EMPLOYEE_PORTAL = False
    settings.AWARENESS_FRONTEND_URL = "https://example.test/EDit/"
    settings.CERTIFICATE_VERIFY_BASE_URL = "https://example.test/EDit/verify/"
    settings.LOGIN_URL = settings.LOGOUT_REDIRECT_URL = "login"


@pytest.mark.parametrize("path", ["/my-progress/", "/programs/basics/", "/certificates/"])
def test_employee_pages_redirect_to_the_experience(client, path):
    response = client.get(path)
    assert response.status_code == 302
    assert response["Location"] == "https://example.test/EDit/"


def test_the_root_welcomes_visitors_instead_of_leaving_for_the_old_experience(client):
    response = client.get("/")
    assert response.status_code == 200 and b"welcome-hero" in response.content


def test_old_verification_links_go_to_the_new_page(client):
    assert client.get("/verify/ABC-123/")["Location"] == "https://example.test/EDit/verify/?id=ABC-123"
    assert client.get("/verify/")["Location"] == "https://example.test/EDit/verify/"


def test_management_api_and_health_are_unaffected(client):
    assert client.get("/healthz").status_code == 200
    assert client.get("/api/v1/config").status_code == 200
    assert client.get("/accounts/login/").status_code == 200
    assert client.get("/manage/")["Location"].startswith("/accounts/login/")


def test_employees_sign_in_and_land_on_their_courses(client):
    """The Academy's own door is the password sign-in page (sign-in links are not offered), and a signed-in employee
    goes to /learn/."""
    assert client.get("/sign-in/")["Location"] == "/accounts/login/"
    client.force_login(make_user("staff@example.test"))
    assert client.get("/")["Location"] == "/learn/"


def test_managers_still_reach_the_dashboard_from_the_root(client):
    from apps.accounts.roles import CAMPAIGN_ADMIN

    user = make_user("admin@example.test", role=CAMPAIGN_ADMIN)
    client.force_login(user)
    response = client.get("/")
    assert response.status_code == 302 and response["Location"].endswith("/manage/")
