"""Employee email-link sign-in (ADR 0002): the link module. Its pages belonged to the retired employee portal and now
lead to the sign-in page (tests/test_legacy_portal.py). All addresses are fictitious."""

import re
from datetime import timedelta

import pytest
from django.core import mail
from django.core.cache import cache
from django.utils import timezone

from apps.accounts import magic_link
from apps.accounts.models import LoginToken
from apps.accounts.roles import ACADEMY_ADMIN
from apps.people.models import Employee

from .conftest import make_user

pytestmark = pytest.mark.django_db


@pytest.fixture(autouse=True)
def _clear_cache():
    cache.clear()
    yield
    cache.clear()


def _token_from_outbox():
    body = mail.outbox[-1].body
    match = re.search(r"/sign-in/link/([A-Za-z0-9_\-]+)/", body)
    assert match, body
    return match.group(1)


def test_known_employee_receives_link_in_their_language(roster):
    assert magic_link.request_link("NORA@example.com", ip="10.0.0.1") is True
    assert len(mail.outbox) == 1
    message = mail.outbox[0]
    assert message.to == ["nora@example.com"]
    assert "رابط" in message.subject  # Arabic subject for an Arabic-preferring employee
    nora = Employee.objects.get(email="nora@example.com")
    assert nora.user is not None and nora.user.has_usable_password() is False
    assert nora.account_status == Employee.AccountStatus.ACTIVE


def test_token_is_stored_only_as_hash(roster):
    magic_link.request_link("james@example.com", ip="10.0.0.1")
    token = _token_from_outbox()
    record = LoginToken.objects.get()
    assert record.token_hash != token
    assert token not in record.token_hash


@pytest.mark.parametrize("email", ["nobody@example.com", "former@example.com", "bounced@example.com"])
def test_ineligible_addresses_get_nothing(roster, email):
    assert magic_link.request_link(email, ip="10.0.0.1") is False
    assert mail.outbox == []
    assert LoginToken.objects.count() == 0


def test_disabled_employee_gets_nothing(roster):
    Employee.objects.filter(email="james@example.com").update(account_status=Employee.AccountStatus.DISABLED)
    assert magic_link.request_link("james@example.com", ip="10.0.0.1") is False


def test_management_accounts_must_use_password(roster):
    admin = make_user("james@example.com", ACADEMY_ADMIN)
    Employee.objects.filter(email="james@example.com").update(user=admin)
    assert magic_link.request_link("james@example.com", ip="10.0.0.1") is False
    assert mail.outbox == []


def test_existing_manager_user_is_not_linked_by_sign_in(roster):
    make_user("layla@example.com", ACADEMY_ADMIN)  # same address, but not yet linked to the employee
    assert magic_link.request_link("layla@example.com", ip="10.0.0.1") is False
    assert Employee.objects.get(email="layla@example.com").user is None


def test_rate_limit_per_address(roster):
    results = [magic_link.request_link("nora@example.com", ip=f"10.0.0.{i}") for i in range(5)]
    assert results == [True, True, True, False, False]


def test_rate_limit_per_ip(roster):
    for _ in range(magic_link.PER_IP_LIMIT[0]):
        magic_link.request_link("unknown@example.com", ip="10.9.9.9")
    assert magic_link.request_link("nora@example.com", ip="10.9.9.9") is False


def test_expired_link_is_rejected(roster):
    magic_link.request_link("james@example.com", ip="10.0.0.1")
    token = _token_from_outbox()
    LoginToken.objects.update(expires_at=timezone.now() - timedelta(seconds=1))
    assert magic_link.token_is_valid(token) is False
    assert magic_link.consume(token) == (None, "")


def test_new_sign_in_invalidates_older_links(roster):
    magic_link.request_link("james@example.com", ip="10.0.0.1")
    first = _token_from_outbox()
    magic_link.request_link("james@example.com", ip="10.0.0.1")
    second = _token_from_outbox()
    user, _ = magic_link.consume(second)
    assert user is not None
    assert magic_link.consume(first) == (None, "")


def test_link_stops_working_if_employee_leaves(roster):
    magic_link.request_link("james@example.com", ip="10.0.0.1")
    token = _token_from_outbox()
    Employee.objects.filter(email="james@example.com").update(employment_status=Employee.EmploymentStatus.INACTIVE)
    assert magic_link.consume(token) == (None, "")
