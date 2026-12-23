"""The home page sends a signed-out visitor to sign in on the address they came through, whatever it is."""


def test_signed_out_home_stays_on_the_same_address(client, settings, db):
    settings.LEGACY_EMPLOYEE_PORTAL = False
    settings.AWARENESS_FRONTEND_URL = "/accounts/login/"
    response = client.get("/", HTTP_HOST="testserver")
    assert response.status_code == 302 and response["Location"] == "/accounts/login/"
