"""The retired employee portal, its certificates and the awareness experience have no pages left. Old certificate links
lead to the certificate check, old sign-in link addresses to the sign-in page, and everything else of theirs is gone."""

import pytest

from tests.conftest import make_user

pytestmark = pytest.mark.django_db


def test_old_verification_links_go_to_the_certificate_check(client):
    response = client.get("/verify/AC-ABCD-EFGH-JKMN/")
    assert response.status_code == 301 and response["Location"] == "/check/AC-ABCD-EFGH-JKMN/"
    response = client.get("/verify/")
    assert response.status_code == 301 and response["Location"] == "/check/"


@pytest.mark.parametrize("path", [
    "/my-progress/", "/settings/", "/programs/basics/", "/certificates/", "/manage/awareness/", "/manage/learning/",
    "/manage/certificates/", "/api/v1/config",
])
def test_the_retired_pages_are_gone(client, path):
    assert client.get(path).status_code == 404


def test_the_root_welcomes_visitors(client):
    response = client.get("/")
    assert response.status_code == 200 and b"welcome-hero" in response.content


def test_management_and_health_are_unaffected(client):
    assert client.get("/healthz").status_code == 200
    assert client.get("/accounts/login/").status_code == 200
    assert client.get("/manage/")["Location"].startswith("/accounts/login/")


def test_employees_sign_in_and_land_on_their_courses(client):
    """The Academy's own door is the password sign-in page (sign-in links are not offered), and a signed-in employee
    goes to /learn/."""
    for path in ("/sign-in/", "/sign-in/sent/", "/sign-in/link/" + "x" * 20 + "/"):
        assert client.get(path)["Location"] == "/accounts/login/"
    client.force_login(make_user("staff@example.test"))
    assert client.get("/")["Location"] == "/learn/"


def test_managers_still_reach_the_dashboard_from_the_root(client):
    from apps.accounts.roles import CAMPAIGN_ADMIN

    user = make_user("admin@example.test", role=CAMPAIGN_ADMIN)
    client.force_login(user)
    response = client.get("/")
    assert response.status_code == 302 and response["Location"].endswith("/manage/")
