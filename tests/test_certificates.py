"""Certificates: PDF, public verification, revocation and reissue. All people are fictitious."""

import pytest
from django.core.cache import cache
from django.urls import reverse
from django.utils import timezone

from apps.accounts.roles import ACADEMY_ADMIN, VIEWER
from apps.certificates import pdf, services
from apps.certificates.models import Certificate, CertificateEvent, new_code, normalise_code
from apps.core.models import AuditLog
from apps.learning import content_loader
from apps.learning.models import QuizAttempt

from .conftest import make_user

pytestmark = pytest.mark.django_db


@pytest.fixture(autouse=True)
def _clear_cache():
    cache.clear()


@pytest.fixture
def program(db):
    return content_loader.load_program(content_loader.CONTENT_ROOT / "general-awareness", publish=True)


@pytest.fixture
def holder(db):
    return make_user("cert.holder@example.com", full_name="نورة أحمد", preferred_language="ar")


@pytest.fixture
def cert(holder, program):
    attempt = QuizAttempt.objects.create(
        user=holder, program=program, number=1, score=92, passed=True, submitted_at=timezone.now(), pass_mark=80
    )
    certificate, created = services.issue_for_attempt(attempt)
    assert created
    return certificate


def test_codes_are_readable_and_normalised():
    code = new_code()
    assert code.startswith("EVA-") and len(code) == 15
    assert not set(code[4:].replace("-", "")) & set("01OI")
    assert normalise_code(code.lower().replace("-", " ")) == code
    assert normalise_code("EVA-12345-ABCDE") is None  # contains 1
    assert normalise_code("nonsense") is None


def test_issue_is_idempotent(cert, holder, program):
    attempt = cert.attempt
    again, created = services.issue_for_attempt(attempt)
    assert again == cert and not created
    assert Certificate.objects.count() == 1
    assert CertificateEvent.objects.filter(certificate=cert, action="issued").count() == 1


def test_pdf_renders_with_arabic_name(cert, settings):
    settings.SITE_URL = "https://academy.example.com"
    data = pdf.render(cert)
    assert data.startswith(b"%PDF") and len(data) > 10_000
    assert pdf.verify_url(cert) == f"https://academy.example.com/verify/{cert.code}/"
    assert pdf.shape("نورة") != "نورة"  # shaped into presentation forms, visual order


def test_owner_can_download_others_cannot(client, cert, holder):
    url = reverse("certificates:download", args=[cert.code])
    assert client.get(url).status_code == 302  # sign in first
    client.force_login(make_user("someone.else@example.com"))
    assert client.get(url).status_code == 404
    client.force_login(holder)
    response = client.get(url)
    assert response.status_code == 200
    assert response["Content-Type"] == "application/pdf"
    assert "no-store" in response["Cache-Control"]


def test_public_verification_shows_minimum(client, cert):
    response = client.get(reverse("certificates:verify", args=[cert.code]))
    html = response.content.decode()
    assert response.status_code == 200
    assert "نورة أحمد" in html and cert.program_title_en in html
    assert "cert.holder@example.com" not in html
    assert "92%" not in html  # no score on the public page
    assert response["X-Robots-Tag"] == "noindex, nofollow"


def test_verification_accepts_loose_input(client, cert):
    loose = cert.code.lower().replace("-", " ")
    response = client.get(reverse("certificates:verify_form"), {"code": loose})
    assert response.status_code == 302
    assert response["Location"] == reverse("certificates:verify", args=[cert.code])


def test_unknown_code_is_404(client):
    assert client.get(reverse("certificates:verify", args=["EVA-AAAAA-BBBBB"])).status_code == 404


def test_verification_is_rate_limited(client, cert):
    from apps.certificates.views import VERIFY_LIMIT

    url = reverse("certificates:verify", args=[cert.code])
    for _ in range(VERIFY_LIMIT[0]):
        client.get(url)
    assert client.get(url).status_code == 429


def test_revoke_requires_permission_and_reason(client, cert):
    url = reverse("certificates_manage:revoke", args=[cert.code])
    client.force_login(make_user("viewer.cert@example.com", VIEWER))
    assert client.post(url, {"reason": "x"}).status_code == 403
    client.force_login(make_user("admin.cert@example.com", ACADEMY_ADMIN))
    client.post(url, {"reason": ""})
    cert.refresh_from_db()
    assert cert.is_valid
    client.post(url, {"reason": "Issued in error"})
    cert.refresh_from_db()
    assert not cert.is_valid and cert.revoke_reason == "Issued in error"
    assert AuditLog.objects.filter(action="certificate.revoked").exists()
    page = client.get(reverse("certificates:verify", args=[cert.code]))
    assert "revoked" in page.content.decode().lower()


def test_revoked_certificate_no_longer_downloadable_by_owner(client, cert, holder):
    services.revoke(cert, actor=make_user("a1@example.com"), reason="Test")
    client.force_login(holder)
    assert client.get(reverse("certificates:download", args=[cert.code])).status_code == 404


def test_reissue_links_old_and_new(client, cert, holder):
    holder.full_name = "Noura Ahmed"
    holder.save()
    admin = make_user("admin.reissue@example.com", ACADEMY_ADMIN)
    client.force_login(admin)
    response = client.post(reverse("certificates_manage:reissue", args=[cert.code]), {"reason": "Name correction"})
    cert.refresh_from_db()
    new = cert.replaced_by
    assert new is not None and new.is_valid and not cert.is_valid
    assert new.holder_name == "Noura Ahmed" and new.score == cert.score and new.completed_at == cert.completed_at
    assert response["Location"] == reverse("certificates_manage:detail", args=[new.code])
    page = client.get(reverse("certificates:verify", args=[cert.code])).content.decode()
    assert new.code in page
    detail = client.get(reverse("certificates_manage:detail", args=[new.code]))
    assert detail.status_code == 200 and cert.code in detail.content.decode()


def test_one_valid_certificate_per_program_constraint(cert, holder, program):
    from django.db import IntegrityError, transaction

    with pytest.raises(IntegrityError), transaction.atomic():
        Certificate.objects.create(
            user=holder, program=program, holder_name="x", program_title_ar="x", program_title_en="x",
            score=90, completed_at=timezone.now(),
        )


def test_manage_list_and_search(client, cert):
    client.force_login(make_user("viewer.list@example.com", VIEWER))
    response = client.get(reverse("certificates_manage:list"), {"q": cert.code.lower()})
    assert response.status_code == 200 and cert.code in response.content.decode()
    assert client.get(reverse("certificates_manage:pdf", args=[cert.code])).status_code == 200


def test_employee_certificates_page(client, cert, holder):
    client.force_login(holder)
    html = client.get(reverse("certificates:mine")).content.decode()
    assert cert.code in html
