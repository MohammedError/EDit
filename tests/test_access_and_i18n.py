import pytest
from django.urls import reverse

from apps.core.models import AuditLog


@pytest.mark.django_db
class TestAccess:
    def test_anonymous_users_are_sent_to_login(self, client):
        for url in (reverse("manage:dashboard"), reverse("people:list"), reverse("email_log")):
            response = client.get(url)
            assert response.status_code == 302 and response.url.startswith("/accounts/login/")
        # The home address welcomes visitors instead (docs/academy/experience/decisions.md D2), with nothing private
        welcome = client.get("/")
        assert welcome.status_code == 200 and b"welcome-hero" in welcome.content and b"/manage/" not in welcome.content

    def test_regular_employee_cannot_reach_administration(self, client, plain_user):
        client.force_login(plain_user)
        assert client.get("/")["Location"] == "/learn/"  # employee home
        for url in (reverse("manage:dashboard"), reverse("people:list"), reverse("email_log"), reverse("manage:provider_status")):
            assert client.get(url).status_code == 403

    def test_viewer_can_read_but_not_change(self, client, viewer_user):
        client.force_login(viewer_user)
        assert client.get(reverse("people:list")).status_code == 200
        assert client.get(reverse("people:create")).status_code == 403
        assert client.get(reverse("people:import")).status_code == 403
        assert client.get(reverse("people:export")).status_code == 403
        assert client.get(reverse("email_log")).status_code == 403
        assert client.get(reverse("manage:provider_status")).status_code == 403

    def test_content_editor_cannot_see_roster_or_mail_settings(self, client, editor_user):
        client.force_login(editor_user)
        assert client.get(reverse("people:list")).status_code == 403
        assert client.get(reverse("manage:provider_status")).status_code == 403

    def test_mail_pages_belong_to_training_administrators(self, admin_client):
        assert admin_client.get(reverse("email_log")).status_code == 200
        assert admin_client.get(reverse("manage:provider_status")).status_code == 200

    def test_campaign_and_broadcast_addresses_are_gone(self, admin_client):
        for path in ("/manage/campaigns/", "/manage/messages/", "/manage/messages/broadcasts/", "/webhooks/email/"):
            assert admin_client.get(path).status_code == 404

    def test_system_admin_site_needs_superuser(self, admin_client):
        response = admin_client.get("/system-admin/")
        assert response.status_code == 302 and "login" in response.url

    def test_login_lockout_after_repeated_failures(self, client, admin_user):
        for _ in range(5):
            client.post(reverse("login"), {"username": admin_user.email, "password": "wrong"})
        response = client.post(reverse("login"), {"username": admin_user.email, "password": "correct-horse-battery-staple"})
        assert response.status_code == 429 or "15" in response.content.decode()
        assert "_auth_user_id" not in client.session

    def test_successful_login(self, client, admin_user):
        response = client.post(reverse("login"), {"username": "ADMIN@example.com", "password": "correct-horse-battery-staple"})
        assert response.status_code == 302


@pytest.mark.django_db
class TestLanguage:
    def test_default_is_arabic_rtl(self, client):
        html = client.get(reverse("login")).content.decode()
        assert '<html lang="ar" dir="rtl"' in html
        assert "تسجيل الدخول" in html

    def test_switching_to_english_sets_ltr_and_persists(self, admin_client, admin_user):
        admin_user.preferred_language = "ar"
        admin_user.save()
        response = admin_client.post(reverse("set_language"), {"language": "en", "next": reverse("people:list")})
        assert response.status_code == 302 and response.url == reverse("people:list")
        html = admin_client.get(reverse("people:list")).content.decode()
        assert '<html lang="en" dir="ltr"' in html
        admin_user.refresh_from_db()
        assert admin_user.preferred_language == "en"

    def test_saved_preference_applies_without_cookie(self, client, admin_user):
        admin_user.preferred_language = "en"
        admin_user.save()
        client.force_login(admin_user)
        assert '<html lang="en" dir="ltr"' in client.get(reverse("people:list")).content.decode()

    def test_open_redirect_is_blocked(self, client):
        response = client.post(reverse("set_language"), {"language": "en", "next": "https://evil.example.org/"})
        assert response.url == "/"


@pytest.mark.django_db
def test_audit_log_is_immutable(admin_user):
    entry = AuditLog.objects.create(actor=admin_user, action="test")
    with pytest.raises(ValueError):
        entry.save()
    with pytest.raises(ValueError):
        entry.delete()


@pytest.mark.django_db
def test_security_headers(client):
    response = client.get(reverse("login"))
    assert "default-src 'self'" in response["Content-Security-Policy"]
    assert response["X-Frame-Options"] == "DENY"
    assert response["X-Content-Type-Options"] == "nosniff"
