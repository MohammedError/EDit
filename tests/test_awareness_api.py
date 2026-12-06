"""Employee API (/api/v1/): email-code sign-in, sessions, journey, assessment, certificates, CORS.

All people and addresses are fictitious (example.com, RFC 2606).
"""

import json
import logging
from datetime import timedelta

import pytest
from django.core.cache import cache
from django.urls import reverse
from django.utils import timezone

from apps.awareness import auth, content, services
from apps.awareness.models import (
    AssessmentAttempt,
    AwarenessCertificate,
    EmailCode,
    Experience,
    Participation,
    ParticipantSession,
)
from apps.core.models import AuditLog
from apps.outbox.models import OutboundEmail
from apps.people.models import Employee
from tests.outbox_helpers import deliver_code_email

pytestmark = pytest.mark.django_db


@pytest.fixture(autouse=True)
def _fresh_cache():
    cache.clear()  # rate-limit counters live in the cache
    yield
    cache.clear()


@pytest.fixture
def employee(db):
    return Employee.objects.create(full_name="Sara Khalid", email="sara@example.com", preferred_language="ar")


def api(client, name, payload=None, *, token=None, method="post", args=None, **extra):
    url = reverse(f"awareness_api:{name}", args=args)
    if token:
        extra["HTTP_AUTHORIZATION"] = f"Bearer {token}"
    if method == "get":
        return client.get(url, **extra)
    return client.post(url, data=json.dumps(payload or {}), content_type="application/json", **extra)


def current_code(employee):
    record = EmailCode.objects.filter(employee=employee).latest("created_at")
    return auth.derive_code(record.nonce)


def wrong_code(employee):
    return f"{(int(current_code(employee)) + 1) % 1_000_000:06d}"


def request_code(client, email, name="Sara Khalid", language="ar"):
    return api(client, "request_code", {"email": email, "name": name, "language": language})


def sign_in(client, employee, name="Sara Khalid", language="ar"):
    assert request_code(client, employee.email, name, language).status_code == 202
    response = api(client, "verify_code", {"email": employee.email, "code": current_code(employee)})
    assert response.status_code == 200, response.content
    return response.json()["token"]


def complete_scenes(client, token):
    for key in content.scene_keys():
        response = api(client, "progress", {"scene": key}, token=token)
        assert response.status_code == 200, response.content
    return response.json()


def wrong_option(key):
    item = content.question(key)
    return next(option for option in item["en"]["options"] if option != item["answer"])


def answer_all(client, token, wrong=()):
    for key in content.question_keys():
        option = wrong_option(key) if key in wrong else content.question(key)["answer"]
        response = api(client, "answer", {"question": key, "option": option}, token=token)
        assert response.status_code == 200, response.content


# ---- Requesting a code ---------------------------------------------------------------------------------------


def test_request_code_looks_identical_for_unknown_addresses(client, employee, settings):
    settings.AWARENESS_OPEN_REGISTRATION = False  # roster-only deployments
    known = request_code(client, employee.email)
    cache.clear()
    unknown = request_code(client, "nobody@example.com")
    assert known.status_code == unknown.status_code == 202
    assert known.json() == unknown.json() == {"status": "sent_if_eligible", "expires_in": 300, "resend_after": 60}
    assert EmailCode.objects.count() == 1
    assert EmailCode.objects.get().employee == employee


def test_open_registration_answers_new_and_known_addresses_identically(client, employee):
    known = request_code(client, employee.email)
    cache.clear()
    new = request_code(client, "new.person@example.com", name="")
    assert known.status_code == new.status_code == 202
    assert known.json() == new.json()


def test_open_registration_creates_an_unverified_self_registered_person(client):
    assert request_code(client, "New.Person@Example.com", name="").status_code == 202
    person = Employee.objects.get(email="new.person@example.com")
    assert person.source == Employee.Source.SELF
    assert person.email_verified_at is None and person.account_status == Employee.AccountStatus.INVITED
    email = OutboundEmail.objects.get()
    assert email.kind == OutboundEmail.Kind.VERIFY_CODE and email.person == person
    assert email.to_email == "new.person@example.com" and email.code == EmailCode.objects.get()


def test_new_registrations_per_network_are_capped_silently(client, settings):
    settings.AWARENESS_NEW_REGISTRATIONS_PER_IP_DAY = 2
    responses = []
    for n in range(3):
        responses.append(request_code(client, f"person{n}@example.com", name=""))
    assert [r.status_code for r in responses] == [202, 202, 202]
    assert len({json.dumps(r.json()) for r in responses}) == 1  # the third looks exactly the same
    assert Employee.objects.filter(source=Employee.Source.SELF).count() == 2


def test_closed_registration_ignores_unknown_addresses(client, settings):
    settings.AWARENESS_OPEN_REGISTRATION = False
    assert request_code(client, "new.person@example.com").status_code == 202
    assert not Employee.objects.exists() and not OutboundEmail.objects.exists()


def test_first_confirmation_activates_and_welcomes_once(client, mailoutbox):
    request_code(client, "new.person@example.com", name="", language="en")
    person = Employee.objects.get()
    response = api(client, "verify_code", {"email": person.email, "code": current_code(person)})
    assert response.status_code == 200
    assert response.json()["state"]["participant"]["name_needed"] is True
    person.refresh_from_db()
    assert person.account_status == Employee.AccountStatus.ACTIVE and person.email_verified_at is not None
    assert OutboundEmail.objects.filter(kind=OutboundEmail.Kind.WELCOME).count() == 1
    cache.clear()
    request_code(client, person.email, name="", language="en")
    api(client, "verify_code", {"email": person.email, "code": current_code(person)})
    kinds = list(OutboundEmail.objects.order_by("pk").values_list("kind", flat=True))
    assert kinds == ["verify_code", "welcome", "signin_code"]  # returning: a sign-in code, no second welcome


def test_the_name_is_needed_before_the_certificate(client):
    request_code(client, "new.person@example.com", name="", language="en")
    person = Employee.objects.get()
    token = api(client, "verify_code", {"email": person.email, "code": current_code(person)}).json()["token"]
    complete_scenes(client, token)
    answer_all(client, token)
    assert api(client, "submit", token=token).json() == {"error": "name_required"}
    assert api(client, "me", {"name": "Lina Haddad"}, token=token).json()["participant"]["name_needed"] is False
    assert api(client, "submit", token=token).json()["certificate"]["holder_name"] == "Lina Haddad"


def test_a_returning_sign_in_keeps_the_name(client, employee):
    sign_in(client, employee, name="Sara Khalid")
    cache.clear()
    request_code(client, employee.email, name="")
    api(client, "verify_code", {"email": employee.email, "code": current_code(employee)})
    assert Participation.objects.get().display_name == "Sara Khalid"


def test_code_email_is_queued_after_commit(client, employee, queued_emails, django_capture_on_commit_callbacks):
    with django_capture_on_commit_callbacks(execute=True):
        request_code(client, employee.email)
    assert queued_emails == [OutboundEmail.objects.get(code=EmailCode.objects.get()).pk]


@pytest.mark.parametrize("change", [
    {"employment_status": Employee.EmploymentStatus.INACTIVE},
    {"email_status": Employee.EmailStatus.BOUNCED},
    {"account_status": Employee.AccountStatus.DISABLED},
])
def test_no_code_for_inactive_undeliverable_or_disabled_employees(client, employee, change):
    Employee.objects.filter(pk=employee.pk).update(**change)
    assert request_code(client, employee.email).status_code == 202
    assert not EmailCode.objects.exists()


def test_request_code_validates_input(client):
    assert request_code(client, "not-an-email").json() == {"error": "invalid_email"}
    assert request_code(client, "sara@example.com", name="S4ra").json() == {"error": "invalid_name"}
    response = api(client, "request_code", method="get")
    assert response.status_code == 405
    url = reverse("awareness_api:request_code")
    assert client.post(url, data="{not json", content_type="application/json").json() == {"error": "invalid_json"}
    assert client.post(url, data="x" * 5000, content_type="application/json").status_code == 413


def test_resend_cooldown(client, employee):
    assert request_code(client, employee.email).status_code == 202
    again = request_code(client, employee.email)
    assert again.status_code == 429
    assert again.json()["error"] == "rate_limited"
    assert 1 <= int(again["Retry-After"]) <= 60


def test_requests_per_address_are_limited(client, employee):
    statuses = []
    for _ in range(6):
        cache.delete_many([k for k in _cooldown_keys(employee.email)])
        statuses.append(request_code(client, employee.email).status_code)
    assert statuses == [202] * 5 + [429]


def _cooldown_keys(email):
    from apps.core import ratelimit

    return [f"awareness:cooldown:{ratelimit.digest(email, 'awareness-email')}"]


def test_a_new_code_replaces_the_previous_one(client, employee):
    request_code(client, employee.email)
    first = current_code(employee)
    cache.delete_many(_cooldown_keys(employee.email))
    request_code(client, employee.email)
    second = current_code(employee)
    assert EmailCode.objects.filter(invalidated_at__isnull=False).count() == 1
    if first != second:  # 1 in a million they collide
        assert api(client, "verify_code", {"email": employee.email, "code": first}).json()["error"] == "invalid_code"
    assert api(client, "verify_code", {"email": employee.email, "code": second}).status_code == 200


# ---- The email itself ----------------------------------------------------------------------------------------


def test_code_email_is_individual_and_in_the_requested_language(client, employee, mailoutbox):
    request_code(client, employee.email, language="en")
    record = EmailCode.objects.get()
    assert deliver_code_email(record.pk) == "accepted"
    assert len(mailoutbox) == 1
    message = mailoutbox[0]
    assert message.to == [employee.email] and not message.cc and not message.bcc
    assert message.subject == "Confirm your email to begin Five Pauses"
    assert current_code(employee) in message.body and "{" not in message.body
    html = message.alternatives[0][0]
    assert 'lang="en"' in html and current_code(employee) in html
    assert "Your 6-digit code is inside" in html  # preheader
    record.refresh_from_db()
    assert record.sent_at is not None
    email = OutboundEmail.objects.get()
    assert email.status == OutboundEmail.Status.ACCEPTED and email.sandbox  # test mode: never left the machine
    assert email.message_id == message.extra_headers["Message-ID"]


def test_arabic_code_email(client, employee, mailoutbox):
    request_code(client, employee.email, name="سارة خالد", language="ar")
    deliver_code_email(EmailCode.objects.get().pk)
    html = mailoutbox[0].alternatives[0][0]
    assert 'dir="rtl"' in html and 'lang="ar"' in html
    assert mailoutbox[0].subject == "أكّد بريدك لتبدأ «خمس وقفات»"
    assert current_code(employee) in mailoutbox[0].body


def test_used_or_replaced_codes_are_not_emailed(client, employee, mailoutbox):
    request_code(client, employee.email)
    record = EmailCode.objects.get()
    EmailCode.objects.filter(pk=record.pk).update(invalidated_at=timezone.now())
    assert deliver_code_email(record.pk) == "cancelled"
    assert mailoutbox == []


def test_code_email_is_not_sent_when_sending_is_blocked(client, employee, mailoutbox, settings):
    settings.EMAIL_TEST_MODE = False  # and no verified provider
    request_code(client, employee.email)
    record = EmailCode.objects.get()
    assert deliver_code_email(record.pk) == "blocked"
    assert mailoutbox == []
    record.refresh_from_db()
    assert record.send_error == "sending_disabled"
    assert OutboundEmail.objects.get().last_error == "sending_disabled"


def test_codes_never_reach_logs_or_the_audit_trail(client, employee, caplog):
    caplog.set_level(logging.DEBUG)
    request_code(client, employee.email)
    code = current_code(employee)
    deliver_code_email(EmailCode.objects.get().pk)
    api(client, "verify_code", {"email": employee.email, "code": wrong_code(employee)})
    api(client, "verify_code", {"email": employee.email, "code": code})
    assert code not in caplog.text
    for entry in AuditLog.objects.all():
        assert code not in json.dumps(entry.details)


# ---- Verifying the code --------------------------------------------------------------------------------------


def test_verify_signs_in_and_starts_the_journey(client, employee):
    request_code(client, employee.email, name="سارة خالد", language="ar")
    response = api(client, "verify_code", {"email": "SARA@example.com", "code": current_code(employee)})
    assert response.status_code == 200
    body = response.json()
    assert len(body["token"]) >= 40
    assert body["state"]["stage"] == "scenes"
    assert body["state"]["participant"] == {"name": "سارة خالد", "language": "ar", "name_needed": False}
    participation = Participation.objects.get()
    assert participation.employee == employee and participation.display_name == "سارة خالد"
    employee.refresh_from_db()
    assert employee.email_verified_at is not None
    session = ParticipantSession.objects.get()
    assert session.token_hash != body["token"] and len(session.token_hash) == 64
    assert timedelta(hours=1, minutes=59) < session.expires_at - timezone.now() <= timedelta(hours=2)


def test_codes_are_single_use(client, employee):
    request_code(client, employee.email)
    code = current_code(employee)
    assert api(client, "verify_code", {"email": employee.email, "code": code}).status_code == 200
    again = api(client, "verify_code", {"email": employee.email, "code": code})
    assert again.status_code == 400 and again.json()["error"] == "invalid_code"


def test_expired_codes_are_rejected(client, employee):
    request_code(client, employee.email)
    EmailCode.objects.update(expires_at=timezone.now() - timedelta(seconds=1))
    response = api(client, "verify_code", {"email": employee.email, "code": current_code(employee)})
    assert response.json()["error"] == "invalid_code"


def _five_wrong(client, email, code):
    return [api(client, "verify_code", {"email": email, "code": code}).json() for _ in range(5)]


def test_five_wrong_codes_lock_the_code(client, employee):
    request_code(client, employee.email)
    results = _five_wrong(client, employee.email, wrong_code(employee))
    assert results == [
        {"error": "invalid_code", "attempts_left": 4},
        {"error": "invalid_code", "attempts_left": 3},
        {"error": "invalid_code", "attempts_left": 2},
        {"error": "invalid_code", "attempts_left": 1},
        {"error": "too_many_attempts", "attempts_left": 0},
    ]
    # Even the right code no longer works; a new one must be requested.
    response = api(client, "verify_code", {"email": employee.email, "code": current_code(employee)})
    assert response.json()["error"] == "too_many_attempts"
    assert EmailCode.objects.get().invalidated_at is not None


def test_unknown_addresses_fail_exactly_like_known_ones(client, employee):
    request_code(client, employee.email)
    known = _five_wrong(client, employee.email, wrong_code(employee))
    request_code(client, "ghost@example.com")
    unknown = _five_wrong(client, "ghost@example.com", "123456")
    assert known == unknown


def test_verify_attempts_per_ip_are_limited(client, settings):
    settings.AWARENESS_CODE_CHECKS_PER_IP_10MIN = 30
    statuses = [
        api(client, "verify_code", {"email": f"person{i}@example.com", "code": "000000"}).status_code
        for i in range(31)
    ]
    assert statuses[:30] == [400] * 30
    assert statuses[30] == 429


def test_code_requests_per_ip_are_limited(client, settings):
    settings.AWARENESS_CODE_REQUESTS_PER_IP_HOUR = 10
    statuses = [request_code(client, f"person{i}@example.com").status_code for i in range(11)]
    assert statuses[:10] == [202] * 10
    assert statuses[10] == 429


def test_an_office_behind_one_address_can_sign_in_together(client):
    """Defaults: 60 colleagues sharing one public IP each request and enter a code within minutes."""
    from django.conf import settings

    assert settings.AWARENESS_CODE_REQUESTS_PER_IP_HOUR >= 200
    assert settings.AWARENESS_CODE_CHECKS_PER_IP_10MIN >= 200
    requests_ = [request_code(client, f"colleague{i}@example.com").status_code for i in range(60)]
    checks = [api(client, "verify_code", {"email": f"colleague{i}@example.com", "code": "000000"}).status_code
              for i in range(60)]
    assert set(requests_) == {202}
    assert set(checks) == {400}  # wrong code, but never rate limited


# ---- Sessions ------------------------------------------------------------------------------------------------


def test_authenticated_endpoints_need_a_bearer_token(client):
    for name, method in (("me", "get"), ("progress", "post"), ("answer", "post"), ("submit", "post"),
                         ("certificate", "get"), ("logout", "post")):
        assert api(client, name, method=method).status_code == 401
        assert api(client, name, method=method, token="x" * 43).status_code == 401


def test_sessions_never_use_cookies(client, employee):
    sign_in(client, employee)
    assert not client.cookies.get("sessionid")


def test_expired_sessions_are_rejected(client, employee):
    token = sign_in(client, employee)
    ParticipantSession.objects.update(expires_at=timezone.now() - timedelta(seconds=1))
    assert api(client, "me", method="get", token=token).status_code == 401


def test_disabling_an_employee_ends_their_session(client, employee):
    token = sign_in(client, employee)
    assert api(client, "me", method="get", token=token).status_code == 200
    Employee.objects.filter(pk=employee.pk).update(account_status=Employee.AccountStatus.DISABLED)
    assert api(client, "me", method="get", token=token).status_code == 401


def test_logout_revokes_the_session(client, employee):
    token = sign_in(client, employee)
    assert api(client, "logout", token=token).status_code == 204
    assert api(client, "me", method="get", token=token).status_code == 401


def test_language_and_name_can_change_until_completion(client, employee):
    token = sign_in(client, employee)
    state = api(client, "me", {"language": "en", "name": "Sara K. Khalid"}, token=token).json()
    assert state["participant"] == {"name": "Sara K. Khalid", "language": "en", "name_needed": False}
    assert api(client, "me", {"name": "Sara 123"}, token=token).json() == {"error": "invalid_name"}


# ---- Journey and assessment ----------------------------------------------------------------------------------


def test_scenes_are_tracked_on_the_server(client, employee):
    token = sign_in(client, employee)
    first = content.scene_keys()[0]
    state = api(client, "progress", {"scene": first}, token=token).json()
    assert state["scenes_seen"] == [first] and state["stage"] == "scenes"
    assert api(client, "progress", {"scene": "made-up"}, token=token).json() == {"error": "unknown_scene"}
    state = complete_scenes(client, token)
    assert state["stage"] == "assessment"
    assert Participation.objects.get().scenes_completed_at is not None


def test_questions_wait_for_the_scenes(client, employee):
    token = sign_in(client, employee)
    key = content.question_keys()[0]
    response = api(client, "answer", {"question": key, "option": content.question(key)["answer"]}, token=token)
    assert response.status_code == 409 and response.json() == {"error": "scenes_incomplete"}


def test_answers_get_immediate_feedback_and_the_first_answer_counts(client, employee):
    token = sign_in(client, employee)
    complete_scenes(client, token)
    key = content.question_keys()[0]
    right = content.question(key)["answer"]
    first = api(client, "answer", {"question": key, "option": wrong_option(key)}, token=token).json()
    assert first["correct"] is False and first["correct_option"] == right
    assert first["explain"]["ar"] and first["explain"]["en"]
    assert "{report_contact}" not in first["explain"]["en"]
    second = api(client, "answer", {"question": key, "option": right}, token=token).json()
    assert second["correct"] is False and second["option"] == first["option"]
    assert api(client, "answer", {"question": key, "option": "nope"}, token=token).json() == {"error": "unknown_option"}
    assert api(client, "answer", {"question": "nope", "option": right}, token=token).json() == {"error": "unknown_question"}


def test_the_state_never_reveals_unanswered_answers(client, employee):
    token = sign_in(client, employee)
    complete_scenes(client, token)
    key = content.question_keys()[0]
    api(client, "answer", {"question": key, "option": wrong_option(key)}, token=token)
    raw = api(client, "me", method="get", token=token).content.decode()
    assert set(json.loads(raw)["attempt"]["answered"]) == {key}
    assert "correct_option" not in raw and "explain" not in raw


def test_submitting_needs_every_answer(client, employee):
    token = sign_in(client, employee)
    complete_scenes(client, token)
    assert api(client, "submit", token=token).json() == {"error": "no_open_attempt"}
    key = content.question_keys()[0]
    api(client, "answer", {"question": key, "option": content.question(key)["answer"]}, token=token)
    assert api(client, "submit", token=token).json() == {"error": "assessment_incomplete"}


def test_full_journey_issues_a_verifiable_certificate(client, employee):
    token = sign_in(client, employee, name="Sara Khalid", language="en")
    complete_scenes(client, token)
    answer_all(client, token)
    body = api(client, "submit", token=token).json()
    total = len(content.question_keys())
    assert body["passed"] is True and body["correct"] == total and body["review"] == []
    assert body["state"]["stage"] == "passed"
    cert = body["certificate"]
    assert cert["holder_name"] == "Sara Khalid" and cert["status"] == "valid"
    assert cert["verify_url"].endswith(f"?id={cert['id']}")
    record = AwarenessCertificate.objects.get()
    assert record.public_id == cert["id"] and record.correct_count == total

    # The employee can fetch it again later, as a PDF and as a preview image of that PDF.
    assert api(client, "certificate", method="get", token=token).json()["certificate"]["id"] == cert["id"]
    pdf = api(client, "certificate_pdf", method="get", token=token)
    assert pdf["Content-Type"] == "application/pdf" and pdf.content.startswith(b"%PDF")
    assert cert["id"] in pdf["Content-Disposition"]
    png = api(client, "certificate_preview", method="get", token=token, QUERY_STRING="lang=ar")
    assert png["Content-Type"] == "image/png" and png.content.startswith(b"\x89PNG")

    # Completion is final: the name is locked and the questions are closed.
    assert api(client, "me", {"name": "Someone Else"}, token=token).json() == {"error": "name_locked"}
    key = content.question_keys()[0]
    again = api(client, "answer", {"question": key, "option": content.question(key)["answer"]}, token=token)
    assert again.json() == {"error": "already_completed"}


def test_a_failed_attempt_can_be_retried(client, employee):
    token = sign_in(client, employee)
    complete_scenes(client, token)
    keys = content.question_keys()
    wrong = keys[:2]  # 3 of 5 correct, below the pass mark of 4
    answer_all(client, token, wrong=wrong)
    body = api(client, "submit", token=token).json()
    assert body["passed"] is False and body["correct"] == len(keys) - 2 and body["certificate"] is None
    assert body["review"] == [content.question(k)["scene"] for k in wrong]
    assert body["state"]["last_result"]["passed"] is False
    assert not AwarenessCertificate.objects.exists()

    answer_all(client, token)
    body = api(client, "submit", token=token).json()
    assert body["passed"] is True
    participation = Participation.objects.get()
    assert participation.attempts_count == 2 and participation.best_correct == len(keys)
    assert list(AssessmentAttempt.objects.order_by("number").values_list("passed", flat=True)) == [False, True]


def test_certificate_issue_is_idempotent(client, employee):
    token = sign_in(client, employee)
    complete_scenes(client, token)
    answer_all(client, token)
    api(client, "submit", token=token)
    participation = Participation.objects.get()
    attempt = participation.attempts.get()
    cert, created = services.issue_certificate(participation, attempt)
    assert created is False and AwarenessCertificate.objects.count() == 1


def test_a_closed_experience_stops_new_answers(client, employee):
    token = sign_in(client, employee)
    complete_scenes(client, token)
    Experience.objects.update(is_open=False)
    key = content.question_keys()[0]
    response = api(client, "answer", {"question": key, "option": content.question(key)["answer"]}, token=token)
    assert response.status_code == 403 and response.json() == {"error": "experience_closed"}
    assert api(client, "config", method="get").json()["experience"]["open"] is False


def test_returning_employees_resume_where_they_left_off(client, employee):
    token = sign_in(client, employee)
    first = content.scene_keys()[0]
    api(client, "progress", {"scene": first}, token=token)
    cache.clear()
    token2 = sign_in(client, employee)
    state = api(client, "me", method="get", token=token2).json()
    assert state["scenes_seen"] == [first]
    assert Participation.objects.count() == 1


# ---- Public verification -------------------------------------------------------------------------------------


def _passed_certificate(client, employee):
    token = sign_in(client, employee)
    complete_scenes(client, token)
    answer_all(client, token)
    api(client, "submit", token=token)
    return AwarenessCertificate.objects.get()


def test_verification_shows_minimal_data(client, employee):
    cert = _passed_certificate(client, employee)
    for typed in (cert.public_id, cert.public_id.lower(), cert.public_id.replace("-", "")):
        response = api(client, "verify_certificate", method="get", args=[typed])
        assert response.status_code == 200
        assert response["X-Robots-Tag"] == "noindex, nofollow"
        body = response.json()
        assert body["status"] == "valid"
        assert set(body["certificate"]) == {"id", "holder_name", "title", "completed_on", "issuer"}
        assert employee.email not in response.content.decode()


def test_verification_of_unknown_and_malformed_ids(client):
    for typed in ("EA-0000-0000-0000", "garbage", "EA-UUUU-UUUU-UUUU"):
        response = api(client, "verify_certificate", method="get", args=[typed])
        assert response.status_code == 404 and response.json() == {"status": "not_found"}


def test_verification_lookups_are_rate_limited(client, settings):
    settings.AWARENESS_CERTIFICATE_LOOKUPS_PER_IP_10MIN = 60
    statuses = [api(client, "verify_certificate", method="get", args=["EA-0000-0000-0000"]).status_code
                for _ in range(61)]
    assert statuses[-1] == 429 and set(statuses[:60]) == {404}


def test_revoked_certificates_show_as_revoked(client, employee, admin_user):
    cert = _passed_certificate(client, employee)
    services.revoke_certificate(cert, actor=admin_user, reason="Issued in error")
    body = api(client, "verify_certificate", method="get", args=[cert.public_id]).json()
    assert body["status"] == "revoked" and body["revoked_on"] and body["replaced_by"] is None


# ---- CORS and the API-only deployment ------------------------------------------------------------------------


def test_cors_allows_only_the_configured_origin(client, settings):
    settings.CORS_ALLOWED_ORIGINS = ["https://pages.example.org"]
    url = reverse("awareness_api:request_code")
    preflight = client.options(
        url, HTTP_ORIGIN="https://pages.example.org", HTTP_ACCESS_CONTROL_REQUEST_METHOD="POST",
        HTTP_ACCESS_CONTROL_REQUEST_HEADERS="content-type",
    )
    assert preflight.status_code == 200
    assert preflight["Access-Control-Allow-Origin"] == "https://pages.example.org"
    assert "Access-Control-Allow-Credentials" not in preflight
    other = client.options(
        url, HTTP_ORIGIN="https://evil.example.net", HTTP_ACCESS_CONTROL_REQUEST_METHOD="POST",
    )
    assert "Access-Control-Allow-Origin" not in other
    # Administration pages never get CORS headers, whatever the origin.
    page = client.get("/accounts/login/", HTTP_ORIGIN="https://pages.example.org")
    assert "Access-Control-Allow-Origin" not in page


def test_api_responses_are_not_cached(client):
    assert api(client, "config", method="get")["Cache-Control"] == "no-store"


def test_api_only_urlconf_exposes_nothing_else(client, settings):
    settings.ROOT_URLCONF = "config.urls_api"
    assert client.get("/api/v1/health").status_code == 200
    assert client.get("/healthz").status_code == 200
    for path in ("/manage/", "/admin/", "/accounts/login/", "/sign-in/", "/", "/api/v1/nope"):
        response = client.get(path)
        assert response.status_code == 404, path
        assert response.json() == {"error": "not_found"}


def test_a_certificate_can_be_retrieved_again_from_another_device(client, employee):
    from django.test import Client

    token = sign_in(client, employee, name="Sara Khalid")
    complete_scenes(client, token)
    answer_all(client, token)
    issued = api(client, "submit", token=token).json()["certificate"]

    other_device = Client()
    cache.clear()  # a different device and network: no shared rate-limit counters
    second = sign_in(other_device, employee, name="Someone Else", language="en")
    state = api(other_device, "me", token=second, method="get").json()
    assert state["stage"] == "passed"
    assert state["certificate"]["id"] == issued["id"]
    assert state["certificate"]["holder_name"] == "Sara Khalid"  # fixed once issued
    pdf = api(other_device, "certificate_pdf", token=second, method="get")
    assert pdf.status_code == 200 and pdf.content[:5] == b"%PDF-"
    # The first device's session stays valid until it expires or signs out.
    assert api(client, "me", token=token, method="get").status_code == 200
