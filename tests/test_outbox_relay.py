"""Authenticated SMTP relay mode: bounces read back over IMAP, and the delivery round-trip that verifies the relay.

No network: IMAP is a fake and sending goes through Django's locmem backend or a stub. Addresses are fictitious.
"""

import pytest
from django.core.management import CommandError, call_command

from apps.campaigns import email_service
from apps.campaigns.email_service import SendResult
from apps.campaigns.models import ProviderVerification
from apps.outbox import relay, tasks
from apps.outbox.models import DeliveryEvent, OutboundEmail
from apps.people.models import Employee

pytestmark = pytest.mark.django_db
S = OutboundEmail.Status
RELAY = {
    "EMAIL_TEST_MODE": False, "EMAIL_HOST": "smtp.relay.example", "EMAIL_PORT": 587, "EMAIL_USE_TLS": True,
    "EMAIL_HOST_USER": "pause.sender@example.com", "EMAIL_HOST_PASSWORD": "app-password-for-tests",
    "EMAIL_RELAY_IMAP_HOST": "imap.relay.example", "DEFAULT_FROM_EMAIL": "Pause <pause.sender@example.com>",
}


@pytest.fixture
def relay_settings(settings):
    for key, value in RELAY.items():
        setattr(settings, key, value)
    return settings


@pytest.fixture
def accepted_row(db):
    person = Employee.objects.create(full_name="Omar Test", email="omar@example.test", preferred_language="en")
    return OutboundEmail.objects.create(kind="welcome", to_email=person.email, language="en", person=person,
                                        idempotency_key="welcome:relay-test", status=S.ACCEPTED,
                                        message_id="<170000.1.abc@example.com>")


def dsn(row, *, action="failed", status="5.1.1", own_id="<dsn-1@mx.example>", with_ref=True):
    """A delivery status notification shaped like Gmail's (multipart/report, delivery-status, original message)."""
    lines = [
        "From: Mail Delivery Subsystem <mailer-daemon@googlemail.example>",
        f"To: {RELAY['EMAIL_HOST_USER']}",
        "Subject: Delivery Status Notification (Failure)",
        f"Message-ID: {own_id}",
        "MIME-Version: 1.0",
        'Content-Type: multipart/report; boundary="b1"; report-type=delivery-status',
        "",
        "--b1", "Content-Type: text/plain; charset=UTF-8", "",
        "Address not found. Your message wasn't delivered.",
        "--b1", "Content-Type: message/delivery-status", "",
        "Reporting-MTA: dns; googlemail.example", "",
        f"Final-Recipient: rfc822; {row.to_email}", f"Action: {action}", f"Status: {status}",
        "Diagnostic-Code: smtp; 550 5.1.1 user unknown", "",
        "--b1", "Content-Type: message/rfc822", "",
        f"Message-ID: {row.message_id}", f"To: {row.to_email}", "Subject: Welcome",
        *([f"X-Pause-Ref: {row.kind}-{row.pk}"] if with_ref else []),
        "", "original body",
        "--b1--", "",
    ]
    return "\r\n".join(lines).encode()


class FakeImap:
    def __init__(self, messages, folders=("INBOX",)):
        self.messages = messages      # number(bytes) -> raw bytes
        self.flags = {}
        self.selected = None
        self.searches = []
        self.folders = folders

    def select(self, name, readonly=False):
        self.selected = name.strip('"')
        return ("OK", [b"1"]) if self.selected in self.folders else ("NO", [b""])

    def search(self, charset, query):
        self.searches.append(query)
        return "OK", [b" ".join(self.messages)]

    def fetch(self, number, what):
        return "OK", [(b"1 (BODY[] {n}", self.messages[number]), b")"]

    def store(self, number, op, flag):
        self.flags.setdefault(number, set()).add(flag)
        return "OK", [b""]

    def list(self):
        return "OK", [b'(\\HasNoChildren) "/" "INBOX"', b'(\\All \\HasNoChildren) "/" "[Gmail]/All Mail"',
                      b'(\\HasNoChildren \\Junk) "/" "[Gmail]/Spam"']

    def logout(self):
        return "BYE", [b""]


def test_parse_report_reads_the_rfc3464_fields_and_the_original_message(accepted_row):
    report = relay.parse_report(dsn(accepted_row))
    assert report.action == "failed" and report.status == "5.1.1" and report.permanent
    assert "user unknown" in report.diagnostic
    assert accepted_row.message_id in report.message_ids and "<dsn-1@mx.example>" not in report.message_ids
    assert report.refs == [("welcome", accepted_row.pk)]


def test_a_bounce_marks_the_row_bounced_suppresses_the_address_and_is_marked_read(relay_settings, accepted_row):
    imap = FakeImap({b"7": dsn(accepted_row)})
    assert relay.poll_bounces(imap=imap) == 1
    accepted_row.refresh_from_db()
    assert accepted_row.status == S.BOUNCED and accepted_row.last_error == "bounced"
    assert not accepted_row.person.__class__.objects.get(pk=accepted_row.person_id).can_receive_email
    assert DeliveryEvent.objects.get(email=accepted_row).event == "RelayBounce"
    assert imap.flags == {b"7": {"\\Seen"}}
    assert 'FROM "mailer-daemon"' in imap.searches[0] and "UNSEEN" in imap.searches[0]
    # The same notification read again (for example by a second worker) is recorded once.
    assert relay.poll_bounces(imap=FakeImap({b"7": dsn(accepted_row)})) == 0
    assert DeliveryEvent.objects.filter(email=accepted_row).count() == 1


def test_a_bounce_is_matched_by_message_id_alone(relay_settings, accepted_row):
    assert relay.poll_bounces(imap=FakeImap({b"1": dsn(accepted_row, with_ref=False)})) == 1
    accepted_row.refresh_from_db()
    assert accepted_row.status == S.BOUNCED


def test_a_delay_notice_marks_the_row_delayed_without_suppressing(relay_settings, accepted_row):
    relay.poll_bounces(imap=FakeImap({b"1": dsn(accepted_row, action="delayed", status="4.4.1")}))
    accepted_row.refresh_from_db()
    assert accepted_row.status == S.DELAYED
    assert Employee.objects.get(pk=accepted_row.person_id).can_receive_email


def test_notifications_about_other_messages_are_left_unread(relay_settings, accepted_row):
    other = OutboundEmail(pk=999999, kind="welcome", to_email="x@example.test", message_id="<not-ours@example.org>")
    imap = FakeImap({b"3": dsn(other, with_ref=False)})
    assert relay.poll_bounces(imap=imap) == 0
    assert imap.flags == {}
    accepted_row.refresh_from_db()
    assert accepted_row.status == S.ACCEPTED


def test_the_periodic_task_is_a_no_op_without_a_relay(settings, monkeypatch):
    settings.EMAIL_RELAY_IMAP_HOST = ""
    monkeypatch.setattr(relay, "connect", lambda: pytest.fail("must not connect"))
    assert tasks.poll_relay_bounces() == 0


def test_roundtrip_verifies_the_relay_only_when_the_code_comes_back(relay_settings, monkeypatch):
    sent = {}

    def fake_send(msg, message_id, connection=None):
        sent["raw"] = msg.message().as_bytes()
        sent["subject"] = msg.subject
        return SendResult(True, provider_message_id=message_id)

    monkeypatch.setattr(email_service, "send", fake_send)
    imap = FakeImap({}, folders=("INBOX", "[Gmail]/All Mail", "[Gmail]/Spam"))
    imap.search = lambda charset, query: ("OK", [b"5"]) if "PAUSECHECK" in query else ("OK", [b""])
    imap.fetch = lambda number, what: ("OK", [(b"5 (BODY[] {n}", sent["raw"]), b")"])
    monkeypatch.setattr(relay, "connect", lambda: imap)
    assert not email_service.provider_verified()

    result = relay.roundtrip(timeout=1)

    assert result.ok and result.folder == "[Gmail]/All Mail" and result.sent_to == RELAY["EMAIL_HOST_USER"]
    assert sent["subject"].startswith("Pause mail relay check PAUSECHECK")
    verification = ProviderVerification.objects.get()
    assert verification.created_by is None and verification.verified_at is not None
    assert email_service.provider_verified() and email_service.can_send_for_real()


def test_roundtrip_does_not_verify_when_nothing_arrives(relay_settings, monkeypatch):
    monkeypatch.setattr(email_service, "send", lambda msg, mid, connection=None, **kw: SendResult(True, provider_message_id=mid))
    imap = FakeImap({}, folders=("INBOX",))
    imap.search = lambda charset, query: ("OK", [b""])
    monkeypatch.setattr(relay, "connect", lambda: imap)
    monkeypatch.setattr(relay.time, "sleep", lambda s: None)
    result = relay.roundtrip(timeout=0)
    assert not result.ok and "did not arrive" in result.error
    assert not ProviderVerification.objects.exists() and not email_service.provider_verified()


def test_roundtrip_refuses_in_test_mode(settings):
    settings.EMAIL_TEST_MODE = True
    assert not relay.roundtrip().ok


def test_verify_command_reports_failure_without_secrets(relay_settings, monkeypatch, capsys):
    monkeypatch.setattr(email_service, "send", lambda msg, mid, connection=None, **kw: SendResult(
        False, error_code="smtp_535", error="535 5.7.8 Username and Password not accepted"))
    with pytest.raises(CommandError) as exc:
        call_command("verify_mail_relay", timeout=1)
    assert "smtp_535" in str(exc.value) and RELAY["EMAIL_HOST_PASSWORD"] not in str(exc.value)


@pytest.mark.parametrize("case, expected", [
    ("test_mode", "sandbox"), ("postal_sandbox", "sandbox"), ("relay_unverified", "off"), ("relay_verified", "live"),
])
def test_the_site_is_told_honestly_where_code_emails_go(client, settings, case, expected):
    from django.urls import reverse

    settings.EMAIL_TEST_MODE = case == "test_mode"
    settings.POSTAL_RELAY_IS_SANDBOX = case == "postal_sandbox"
    if case.startswith("relay"):
        for key, value in RELAY.items():
            setattr(settings, key, value)
    if case == "relay_verified":
        ProviderVerification.objects.create(fingerprint=email_service.provider_fingerprint(), sent_to="x@example.com",
                                            code_hash="!", verified_at="2026-12-06T00:00:00Z")
    assert client.get(reverse("awareness_api:config")).json()["email_delivery"] == expected
