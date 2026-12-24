"""Anyone creates an ordinary employee account with an address they own; there is exactly one Administrator.
People and addresses are made up."""

import datetime
import re

import pytest
from django.contrib.auth.models import Group
from django.core import mail
from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.core.management.base import CommandError
from django.urls import reverse
from django.utils import timezone

from apps.accounts import registration, tasks
from apps.accounts.models import EmailVerification, User
from apps.core.models import AuditLog
from apps.people.models import Employee

pytestmark = pytest.mark.django_db
PASSWORD = "Correct-horse-battery-7"


def cache_clear():
    from django.core.cache import cache

    cache.clear()


@pytest.fixture(autouse=True)
def _fresh_limits():
    cache_clear()  # the sending and guessing limits count per address and per network address


@pytest.fixture(autouse=True)
def _tasks_now(monkeypatch):
    """Account emails are sent by the worker; here they run at once."""
    for name in ("send_verification", "send_account_exists", "send_account_ready", "send_password_reset", "send_password_changed"):
        task = getattr(tasks, name)
        monkeypatch.setattr(task, "delay", lambda *a, _t=task: _t.run(*a))


@pytest.fixture
def staff_member(db):
    """Someone the company added to its own list before they registered."""
    return Employee.objects.create(full_name="Sample Person", email="person@example.com", preferred_language="en")


def sign_up(client, email="person@example.com", password=PASSWORD, again=None, language="en", name="Sample Person", **extra):
    return client.post(reverse("sign_up"), {"full_name": name, "email": email, "password": password,
                                            "password_again": again or password, "language": language, **extra})


def code_in(message):
    """The six-digit code an account email carries; such an email has no link at all (see apps/accounts/codes.py)."""
    assert not re.findall(r"https?://", message.body) and not re.findall(r'href="https?://', message.alternatives[0][0])
    return re.search(r"^(\d{6})$", message.body, re.M).group(1)


def other_than(code):
    return "000000" if code != "000000" else "111111"


def activate(client, email):
    code = code_in(mail.outbox[-1])
    response = client.post(reverse("sign_up_sent"), {"code": code})
    assert response.status_code == 302 and response["Location"] == reverse("learn:home")
    return User.objects.get(email=email)


@pytest.mark.parametrize("email", ["sara.ahmed@gmail.com", "sara.ahmed@outlook.com"])
def test_anyone_registers_with_an_address_they_own_and_becomes_an_ordinary_employee(client, email):
    response = sign_up(client, email=email, name="Sara Ahmed")
    assert response.status_code == 302 and response.url == reverse("sign_up_sent")
    user = User.objects.get(email=email)
    assert not user.is_active and user.check_password(PASSWORD) and user.full_name == "Sara Ahmed"
    refused = client.post(reverse("login"), {"username": email, "password": PASSWORD})
    assert refused.status_code == 302 and refused.url.startswith(reverse("sign_up_sent"))  # not in until confirmed: the code page
    assert not client.session.get("_auth_user_id")
    message = mail.outbox[-1]
    assert message.subject == "Your EVES ARTS Academy activation code" and message.to == [email]
    code = code_in(message)
    stored = EmailVerification.objects.get(user=user, revoked_at=None)
    assert code not in stored.token_hash + stored.code_hash  # only an HMAC of it is stored
    assert client.get(reverse("sign_up_sent")).status_code == 200 and not User.objects.get(pk=user.pk).is_active
    response = client.post(reverse("sign_up_sent"), {"code": code})
    assert response.status_code == 302 and response.url == reverse("learn:home")  # no administrator approval
    user.refresh_from_db()
    employee = Employee.objects.get(user=user)
    assert user.is_active and employee.source == Employee.Source.ACADEMY and employee.email_verified_at
    assert not (user.is_superuser or user.is_staff or user.groups.exists() or user.user_permissions.exists())
    assert mail.outbox[-1].subject == "Welcome to EVES ARTS Academy"
    client.logout()
    assert registration.confirm_code(email, code, ip="203.0.113.7") == (None, "wrong")  # once only
    client.post(reverse("login"), {"username": email, "password": PASSWORD})
    for page in ("/manage/", "/studio/", "/manage/employees/", "/manage/training/", "/system-admin/"):
        assert client.get(page).status_code in (302, 403, 404), page  # an employee sees no management page
    client.logout()
    assert client.post(reverse("login"), {"username": email, "password": PASSWORD}).status_code == 302
    assert code not in str(list(AuditLog.objects.values_list("details", flat=True)))


def test_a_request_cannot_ask_for_a_role_or_rights(client):
    sign_up(client, email="climber@outlook.com", is_superuser="on", is_staff="on", groups="1", role="system_admin",
            source="roster", is_active="on")
    user = User.objects.get(email="climber@outlook.com")
    assert not (user.is_active or user.is_superuser or user.is_staff or user.groups.exists())
    user = activate(client, "climber@outlook.com")
    assert not (user.is_superuser or user.is_staff or user.groups.exists())
    assert Employee.objects.get(user=user).source == Employee.Source.ACADEMY


def test_someone_on_the_company_list_is_joined_to_their_record(client, staff_member):
    sign_up(client)
    user = activate(client, "person@example.com")
    staff_member.refresh_from_db()
    assert staff_member.user == user and staff_member.source == Employee.Source.ROSTER and staff_member.email_verified_at
    assert Employee.objects.filter(email="person@example.com").count() == 1


def test_a_participant_of_the_earlier_experience_becomes_an_academy_employee(client):
    Employee.objects.create(full_name="Visitor", email="visitor@gmail.com", source=Employee.Source.SELF)
    sign_up(client, email="visitor@gmail.com", name="Visitor")
    user = activate(client, "visitor@gmail.com")
    assert Employee.objects.get(email="visitor@gmail.com").user == user
    assert Employee.objects.get(email="visitor@gmail.com").source == Employee.Source.ACADEMY


def test_people_the_company_switched_off_cannot_register(client):
    Employee.objects.create(full_name="Former", email="former@example.com", employment_status="inactive")
    Employee.objects.create(full_name="Blocked", email="blocked@example.com", account_status="disabled")
    for email in ("former@example.com", "blocked@example.com"):
        response = sign_up(client, email=email)
        assert response.url == reverse("sign_up_sent")  # the same page as anyone else
        assert not User.objects.filter(email=email).exists()


def test_a_new_employee_is_reached_by_training_for_everyone(client):
    from apps.courses import audience

    sign_up(client, email="newcomer@gmail.com", name="New Comer")
    user = activate(client, "newcomer@gmail.com")
    assert audience.staff().filter(user=user).exists()


def test_an_existing_account_is_told_by_email_and_left_unchanged(client, staff_member):
    user = User.objects.create_user(email="person@example.com", password="Old-password-12345", preferred_language="en")
    staff_member.user = user
    staff_member.save()
    response = sign_up(client)
    assert response.url == reverse("sign_up_sent")  # the same page as anyone else
    user.refresh_from_db()
    assert user.check_password("Old-password-12345")  # nobody can take over an account by signing up again
    assert mail.outbox[-1].subject == "You already have an EVES ARTS Academy account"


def test_management_accounts_cannot_be_created_or_taken_over_by_signing_up(client, tmp_path):
    manager = User.objects.create_user(email="manager@example.com", password="Manager-pass-12345", is_active=True)
    manager.groups.add(Group.objects.get(name="campaign_admin"))
    call_command("create_administrator", email="admin@example.com", file=str(tmp_path / "a.txt"))
    for email in ("manager@example.com", "admin@example.com"):
        sign_up(client, email=email)
    manager.refresh_from_db()
    assert manager.check_password("Manager-pass-12345") and manager.is_active
    assert User.objects.filter(is_superuser=True).count() == 1
    assert not Employee.objects.filter(email__in=["manager@example.com", "admin@example.com"]).exists()


def test_weak_or_mismatched_passwords_and_missing_names_are_refused_on_the_form(client):
    assert sign_up(client, password="short").status_code == 400
    assert sign_up(client, again="Something-else-entirely-9").status_code == 400
    assert sign_up(client, name="").status_code == 400
    assert not User.objects.filter(email="person@example.com").exists()


def test_a_double_tap_sends_one_code(client):
    """24 December 2026: the form went twice a second apart, the second code cancelled the first, and the first email's
    code was refused. Now the second send is skipped, and an earlier code would still work anyway."""
    sign_up(client)
    sign_up(client)
    codes_sent = [m for m in mail.outbox if m.to == ["person@example.com"]]
    assert len(codes_sent) == 1 and EmailVerification.objects.exclude(code_hash="").count() == 1


def test_earlier_codes_keep_working_until_they_expire(client):
    sign_up(client)
    code_in(mail.outbox[-1])  # the first email: a code and no link
    assert registration.resend("person@example.com", ip="203.0.113.5") == registration.Outcome.LIMITED  # one minute apart
    cache_clear()
    assert registration.resend("person@example.com", ip="203.0.113.5") == registration.Outcome.SENT
    assert mail.outbox[-1].subject == "Your new activation code"
    cache_clear()
    registration.resend("person@example.com", ip="203.0.113.5")
    cache_clear()
    registration.resend("person@example.com", ip="203.0.113.5")  # a fourth code: only the three newest stay good
    assert EmailVerification.objects.exclude(code_hash="").filter(revoked_at=None).count() == 3
    second = code_in(mail.outbox[-3])
    assert client.post(reverse("sign_up_sent"), {"code": second}).status_code == 302  # an earlier email's code works
    assert User.objects.get(email="person@example.com").is_active
    assert not EmailVerification.objects.exclude(code_hash="").filter(used_at=None, revoked_at=None).exists()  # all used up


def test_codes_expire(client):
    sign_up(client)
    code = code_in(mail.outbox[-1])
    EmailVerification.objects.update(expires_at=timezone.now() - datetime.timedelta(seconds=1))
    assert client.post(reverse("sign_up_sent"), {"code": code}).status_code == 400
    assert not User.objects.get(email="person@example.com").is_active
    assert not EmailVerification.objects.filter(code_hash__contains=code).exists()  # never stored as it is


def test_five_wrong_codes_cancel_the_code_and_guessing_is_stopped(client):
    from apps.accounts import codes

    sign_up(client)
    code = code_in(mail.outbox[-1])
    cache_clear()
    registration.resend("person@example.com", ip="203.0.113.5")
    newer = code_in(mail.outbox[-1])
    wrong = next(c for c in ("000000", "111111", "222222") if c not in (code, newer))
    for _ in range(codes.ATTEMPTS):
        assert client.post(reverse("sign_up_sent"), {"code": wrong}).status_code == 400
    for good in (code, newer):  # five wrong tries in all cancel every code that was still good
        assert client.post(reverse("sign_up_sent"), {"code": good}).status_code == 400
    cache_clear()
    for n in range(registration.CONFIRM_FAILURES.count):
        registration.confirm_code("nobody@example.com", f"{n:06d}", ip="203.0.113.9")
    registration.resend("person@example.com", ip="203.0.113.5")
    fresh = code_in(mail.outbox[-1])
    assert registration.confirm_code("person@example.com", fresh, ip="203.0.113.9") == (None, "limited")  # this network
    user, state = registration.confirm_code("person@example.com", fresh, ip="203.0.113.10")
    assert state == "valid" and user.is_active


def test_the_code_is_typed_in_any_digits_and_later_from_another_page(client):
    sign_up(client, email="later@example.com")
    code = code_in(mail.outbox[-1])
    other = client.__class__()  # another browser: the address is typed with the code
    page = other.get(reverse("sign_up_sent"))
    assert page.status_code == 200 and 'name="email"' in page.content.decode()
    assert other.post(reverse("sign_up_sent"), {"email": "someone.else@example.com", "code": code}).status_code == 400
    arabic = code.translate(str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩"))
    response = other.post(reverse("sign_up_sent"), {"email": "Later@Example.com", "code": f"{arabic[:3]} {arabic[3:]}"})
    assert response.status_code == 302 and User.objects.get(email="later@example.com").is_active


def test_signing_in_before_activating_leads_to_the_code(client):
    sign_up(client, email="waiting@example.com")
    fresh = client.__class__()
    wrong = fresh.post(reverse("login"), {"username": "waiting@example.com", "password": "Not-the-password-1"})
    assert wrong.status_code == 200  # the usual refusal: nothing said about the account
    response = fresh.post(reverse("login"), {"username": "waiting@example.com", "password": PASSWORD})
    assert response.status_code == 302 and response["Location"] == reverse("sign_up_sent") + "?pending=1"
    page = fresh.get(response["Location"]).content.decode()
    assert "waiting@example.com" in page and 'name="email"' not in page
    assert fresh.post(reverse("sign_up_sent"), {"code": code_in(mail.outbox[-1])}).status_code == 302


def test_an_administrator_handed_link_still_confirms(client):
    sign_up(client)
    token = registration.issue(User.objects.get(email="person@example.com"))
    assert registration.check(token) == "valid"
    assert client.post(reverse("verify_email", args=[token])).status_code == 302
    assert User.objects.get(email="person@example.com").is_active


def test_guessing_links_is_stopped(client):
    for n in range(registration.CONFIRM_FAILURES.count):
        client.post(reverse("verify_email", args=[f"guess{n}"]))
    sign_up(client)
    token = registration.issue(User.objects.get(email="person@example.com"))
    response = client.post(reverse("verify_email", args=[token]))
    assert response.status_code == 400 and not User.objects.get(email="person@example.com").is_active  # blocked for now


def test_sending_is_limited_per_address(client):
    for _ in range(registration.PER_EMAIL.count + 2):
        sign_up(client)
    assert len(mail.outbox) <= registration.PER_EMAIL.count


def test_activation_emails_reach_any_address_with_real_sending(client, settings):
    settings.EMAIL_TEST_MODE = False
    sign_up(client, email="anyone@outlook.com")
    assert mail.outbox and mail.outbox[-1].to == ["anyone@outlook.com"]


@pytest.mark.parametrize("language", ["ar", "en"])
def test_one_welcome_follows_confirmation_and_names_no_course(client, language):
    from apps.courses.models import Course

    titles = list(Course.objects.values_list("title", flat=True))
    sign_up(client, email="new.person@outlook.com", language=language)
    activate(client, "new.person@outlook.com")
    welcomes = [m for m in mail.outbox if m.subject in ("Welcome to EVES ARTS Academy", "أهلا بك في أكاديمية فنون حواء")]
    assert len(welcomes) == 1 and welcomes[0].to == ["new.person@outlook.com"]
    welcome = welcomes[0]
    assert welcome.subject == ("أهلا بك في أكاديمية فنون حواء" if language == "ar" else "Welcome to EVES ARTS Academy")
    html = welcome.alternatives[0][0]
    assert reverse("learn:home") in welcome.body and not any(title in html for title in titles)
    # Written without punctuation, as every visible line of the Academy is (links excepted).
    words = re.sub(r"https?://\S+", "", welcome.body)
    assert not re.search(r"[.,;:!?،؛؟]", words), words
    assert "/sign-up/verify/" not in welcome.body and not re.search(r"^\d{6}$", welcome.body, re.M)  # nothing secret


# ---- Choosing a new password ------------------------------------------------------------------------------------

@pytest.fixture
def member(client):
    sign_up(client, email="member@gmail.com", name="Member")
    user = activate(client, "member@gmail.com")
    client.logout()
    return user


def test_a_forgotten_password_is_replaced_with_a_code_that_works_once(client, member):
    response = client.post(reverse("password_reset"), {"email": "member@gmail.com"})
    assert response.status_code == 302 and response.url == reverse("password_reset_sent")
    message = mail.outbox[-1]
    assert message.subject == "Your EVES ARTS Academy password reset code" and message.to == ["member@gmail.com"]
    code = code_in(message)
    url = reverse("password_reset_sent")
    assert client.get(url).status_code == 200 and User.objects.get(pk=member.pk).check_password(PASSWORD)
    assert client.post(url, {"code": other_than(code), "password": "New-river-stone-42"}).status_code == 400
    # A right code with a password that misses the rules is not used up.
    assert client.post(url, {"code": code, "password": "short"}).status_code == 400
    assert client.post(url, {"code": code, "password": "New-river-stone-42", "password_again": "Other-river-stone-42"}).status_code == 400
    response = client.post(url, {"code": code, "password": "New-river-stone-42"})
    assert response.status_code == 302 and "reset=1" in response.url
    member.refresh_from_db()
    assert member.check_password("New-river-stone-42") and not member.check_password(PASSWORD)
    assert mail.outbox[-1].subject == "Your EVES ARTS Academy password was changed"
    other = client.__class__()
    assert other.post(url, {"email": "member@gmail.com", "code": code, "password": "Third-river-stone-42"}).status_code == 400  # once
    assert client.post(reverse("login"), {"username": "member@gmail.com", "password": "New-river-stone-42"}).status_code == 302
    assert code not in str(list(AuditLog.objects.values_list("details", flat=True)))


def test_reset_codes_expire(client, member):
    client.post(reverse("password_reset"), {"email": "member@gmail.com"})
    code = code_in(mail.outbox[-1])
    EmailVerification.objects.filter(purpose="reset").update(expires_at=timezone.now() - datetime.timedelta(seconds=1))
    assert client.post(reverse("password_reset_sent"), {"code": code, "password": "New-river-stone-42"}).status_code == 400
    assert User.objects.get(pk=member.pk).check_password(PASSWORD)


def test_an_administrator_handed_reset_link_still_works(client, member):
    from apps.accounts import recovery

    link = recovery.link_for(member)
    path = link[link.index("/password/new/"):]
    assert client.post(path, {"password": "Handed-river-stone-42"}).status_code == 302
    assert User.objects.get(pk=member.pk).check_password("Handed-river-stone-42")


def test_unknown_addresses_and_the_administrator_get_no_reset_and_the_same_page(client, tmp_path):
    call_command("create_administrator", email="admin@example.com", file=str(tmp_path / "a.txt"))
    for email in ("nobody@outlook.com", "admin@example.com"):
        response = client.post(reverse("password_reset"), {"email": email})
        assert response.status_code == 302 and response.url == reverse("password_reset_sent")
    assert not mail.outbox  # email alone never opens the Administrator account


def test_reset_requests_and_guesses_are_limited(client, member):
    from apps.accounts import recovery

    for _ in range(3):
        client.post(reverse("password_reset"), {"email": "member@gmail.com"})
    assert len([m for m in mail.outbox if "reset code" in m.subject]) == 1  # one a minute per address
    for n in range(recovery.FAILURES.count):
        client.post(reverse("password_reset_sent"), {"code": f"{n:06d}", "password": "New-river-stone-42"})
    code = code_in(next(m for m in mail.outbox if "reset code" in m.subject))
    assert client.post(reverse("password_reset_sent"), {"code": code, "password": "New-river-stone-42"}).status_code == 400
    assert User.objects.get(pk=member.pk).check_password(PASSWORD)  # blocked for now


def test_a_new_employee_can_also_use_a_sign_in_link(client, member, monkeypatch):
    from apps.accounts import magic_link

    assert magic_link.request_link("member@gmail.com", ip="198.51.100.7")


# ---- The one Administrator ---------------------------------------------------------------------------------------

def test_there_can_only_be_one_administrator(tmp_path):
    file = tmp_path / "admin.txt"
    call_command("create_administrator", email="admin@example.com", file=str(file))
    admin = User.objects.get(email="admin@example.com")
    assert admin.is_superuser and admin.groups.filter(name="system_admin").exists()
    assert "Password" in file.read_text() and admin.check_password(file.read_text().split("Password")[1].split()[0])
    with pytest.raises(CommandError):
        call_command("create_administrator", email="second@example.com", file=str(tmp_path / "second.txt"))
    with pytest.raises(ValidationError):
        User.objects.create_superuser(email="sneaky@example.com", password="Whatever-12345")
    other = User.objects.create_user(email="other@example.com", password="Whatever-12345")
    other.is_superuser = True
    with pytest.raises(ValidationError):
        other.save()


def test_the_full_role_cannot_be_given_to_anyone_else(tmp_path):
    call_command("create_administrator", email="admin@example.com", file=str(tmp_path / "a.txt"))
    full = Group.objects.get(name="system_admin")
    manager = User.objects.create_user(email="manager@example.com", password="Whatever-12345")
    from django.db import transaction

    with pytest.raises(ValidationError), transaction.atomic():
        manager.groups.add(full)
    with pytest.raises(ValidationError), transaction.atomic():
        full.user_set.add(manager)
    assert not manager.groups.filter(name="system_admin").exists()


def test_only_the_administrator_opens_the_admin_site(client, tmp_path):
    call_command("create_administrator", email="admin@example.com", file=str(tmp_path / "a.txt"))
    staff = User.objects.create_user(email="staff@example.com", password="Whatever-12345", is_staff=True)
    staff.groups.add(Group.objects.get(name="campaign_admin"))
    client.force_login(staff)
    assert client.get("/system-admin/").status_code == 302  # sent to the admin's own sign-in, not let in
    client.force_login(User.objects.get(email="admin@example.com"))
    assert client.get("/system-admin/").status_code == 200


def test_an_account_page_cannot_raise_its_own_rights(client, staff_member):
    user = User.objects.create_user(email="person@example.com", password="Whatever-12345")
    client.force_login(user)
    client.post(reverse("account"), {"language": "en", "is_superuser": "on", "is_staff": "on", "groups": "1"})
    user.refresh_from_db()
    assert not user.is_superuser and not user.is_staff and not user.groups.exists()
