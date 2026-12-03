import pytest
from django.urls import reverse

from apps.campaigns.models import Campaign
from apps.core.models import AuditLog


@pytest.fixture
def draft(admin_user):
    return Campaign.objects.create(name="Draft", subject_ar="ع", body_ar="ع", subject_en="e", body_en="e", created_by=admin_user)


@pytest.mark.django_db
class TestAccess:
    def test_anonymous_users_are_sent_to_login(self, client):
        for url in ("/", reverse("manage:dashboard"), reverse("people:list"), reverse("campaigns:list")):
            response = client.get(url)
            assert response.status_code == 302 and "/accounts/login/" in response.url

    def test_regular_employee_cannot_reach_administration(self, client, plain_user, draft):
        client.force_login(plain_user)
        assert client.get("/").status_code == 200  # employee home
        for url in (reverse("manage:dashboard"), reverse("people:list"), reverse("campaigns:list")):
            assert client.get(url).status_code == 403
        response = client.post(reverse("campaigns:launch", args=[draft.pk]), {"confirmed_count": 0, "when": "now"})
        assert response.status_code == 403

    def test_viewer_can_read_but_not_change(self, client, viewer_user, draft):
        client.force_login(viewer_user)
        assert client.get(reverse("people:list")).status_code == 200
        assert client.get(reverse("campaigns:detail", args=[draft.pk])).status_code == 200
        assert client.get(reverse("people:create")).status_code == 403
        assert client.get(reverse("people:import")).status_code == 403
        assert client.get(reverse("people:export")).status_code == 403
        assert client.get(reverse("campaigns:launch", args=[draft.pk])).status_code == 403
        assert client.post(reverse("campaigns:test", args=[draft.pk]), {"language": "en"}).status_code == 403

    def test_content_editor_drafts_but_cannot_launch_or_see_roster(self, client, editor_user, draft):
        client.force_login(editor_user)
        assert client.get(reverse("campaigns:create")).status_code == 200
        assert client.get(reverse("campaigns:launch", args=[draft.pk])).status_code == 403
        assert client.get(reverse("people:list")).status_code == 403
        assert client.get(reverse("manage:provider_status")).status_code == 403

    def test_admin_can_launch_via_ui_with_confirmation(self, admin_client, draft, roster, django_capture_on_commit_callbacks):
        url = reverse("campaigns:launch", args=[draft.pk])
        page = admin_client.get(url)
        assert page.status_code == 200 and "3" in page.content.decode()
        admin_client.post(url, {"confirmed_count": 2, "when": "now"})
        draft.refresh_from_db()
        assert draft.status == Campaign.Status.DRAFT  # wrong number -> nothing sent
        with django_capture_on_commit_callbacks(execute=True):
            admin_client.post(url, {"confirmed_count": 3, "when": "now"})
        draft.refresh_from_db()
        assert draft.status in (Campaign.Status.SENDING, Campaign.Status.COMPLETED)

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
        assert '<html lang="ar" dir="rtl">' in html
        assert "تسجيل الدخول" in html

    def test_switching_to_english_sets_ltr_and_persists(self, admin_client, admin_user):
        admin_user.preferred_language = "ar"
        admin_user.save()
        response = admin_client.post(reverse("set_language"), {"language": "en", "next": reverse("people:list")})
        assert response.status_code == 302 and response.url == reverse("people:list")
        html = admin_client.get(reverse("people:list")).content.decode()
        assert '<html lang="en" dir="ltr">' in html
        admin_user.refresh_from_db()
        assert admin_user.preferred_language == "en"

    def test_saved_preference_applies_without_cookie(self, client, admin_user):
        admin_user.preferred_language = "en"
        admin_user.save()
        client.force_login(admin_user)
        assert '<html lang="en" dir="ltr">' in client.get(reverse("people:list")).content.decode()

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
