"""Sending from a personal Outlook.com mailbox through Microsoft Graph (delegated). Graph is mocked: nothing is sent."""

import base64
import os

import pytest
import requests
from django.core.mail import EmailMultiAlternatives

from apps.core import mail_graph
from apps.outbox import email_service
from apps.outbox.models import GraphTokenCache

pytestmark = pytest.mark.django_db
KEY = base64.urlsafe_b64encode(os.urandom(32)).decode().rstrip("=")


@pytest.fixture(autouse=True)
def graph_settings(settings, monkeypatch):
    settings.GRAPH_CLIENT_ID = "00000000-0000-0000-0000-000000000001"
    settings.GRAPH_SENDER = "academy.sender@example.org"
    settings.GRAPH_SENDER_NAME = "EVE'S ARTS Academy"
    settings.GRAPH_TOKEN_KEY = KEY
    monkeypatch.setattr(mail_graph, "delegated_token", lambda: "test-access-token")
    monkeypatch.setattr(mail_graph.time, "sleep", lambda s: None)


class Reply:
    def __init__(self, status, headers=None, body=None):
        self.status_code, self.headers, self._body = status, headers or {}, body or {}

    def json(self):
        return self._body


def message():
    rendered = email_service.RenderedEmail("Subject line", "Text body", "<p>Hi</p><img src='cid:academy-logo'>", "en")
    msg, _ = email_service.build_message(rendered, "person@example.org")
    email_service.attach_inline(msg, [("academy-logo", b"\x89PNG fake")])
    msg.attach("certificate.pdf", b"%PDF-1.4 fake", "application/pdf")
    return msg


def test_the_token_cache_is_stored_encrypted_and_reads_back(settings):
    import msal

    cache = msal.SerializableTokenCache()
    cache.deserialize('{"RefreshToken": {"k": {"secret": "refresh-secret-value"}}}')
    mail_graph.save_cache(cache, force=True)
    stored = bytes(GraphTokenCache.objects.get(name=mail_graph.CACHE_NAME).ciphertext)
    assert b"refresh-secret-value" not in stored
    assert "refresh-secret-value" in mail_graph.load_cache().serialize()
    settings.GRAPH_TOKEN_KEY = base64.urlsafe_b64encode(os.urandom(32)).decode()
    with pytest.raises(Exception):
        mail_graph.load_cache()  # another key cannot open it


def test_the_payload_keeps_inline_pictures_attachments_and_the_sender_name(monkeypatch):
    seen = {}

    def post(url, json, headers, timeout):
        seen.update(url=url, json=json, auth=headers["Authorization"])
        return Reply(202)

    monkeypatch.setattr(mail_graph.requests, "post", post)
    assert mail_graph.GraphDelegatedBackend().send_messages([message()]) == 1
    sent = seen["json"]["message"]
    assert seen["url"].endswith("/me/sendMail") and seen["auth"] == "Bearer test-access-token"
    assert sent["from"]["emailAddress"] == {"name": "EVE'S ARTS Academy", "address": "academy.sender@example.org"}
    assert [r["emailAddress"]["address"] for r in sent["toRecipients"]] == ["person@example.org"]
    logo = next(a for a in sent["attachments"] if a.get("contentId") == "academy-logo")
    assert logo["isInline"] is True
    assert any(a["name"] == "certificate.pdf" and not a.get("isInline") for a in sent["attachments"])
    assert sent["body"]["contentType"] == "HTML"


def test_throttling_is_retried_and_then_succeeds(monkeypatch):
    replies = iter([Reply(429, {"Retry-After": "3"}), Reply(503), Reply(202)])
    monkeypatch.setattr(mail_graph.requests, "post", lambda *a, **k: next(replies))
    assert mail_graph.GraphDelegatedBackend().send_messages([message()]) == 1


def test_a_timeout_after_sending_is_never_retried(monkeypatch):
    calls = []

    def post(*a, **k):
        calls.append(1)
        raise requests.ReadTimeout()

    monkeypatch.setattr(mail_graph.requests, "post", post)
    with pytest.raises(mail_graph.GraphError) as error:
        mail_graph.GraphDelegatedBackend().send_messages([message()])
    assert len(calls) == 1 and error.value.unknown and not error.value.temporary


def test_a_refused_message_is_reported_permanently(monkeypatch):
    monkeypatch.setattr(mail_graph.requests, "post", lambda *a, **k: Reply(403, body={"error": {"code": "ErrorAccessDenied"}}))
    with pytest.raises(mail_graph.GraphError) as error:
        mail_graph.GraphDelegatedBackend().send_messages([message()])
    assert error.value.code == "ErrorAccessDenied" and not error.value.temporary


def test_the_mail_server_is_never_sent_a_burst(settings):
    from django.core import mail as django_mail

    settings.EMAIL_TEST_MODE = False
    settings.EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
    settings.EMAIL_HOURLY_LIMIT = 3
    results = []
    for n in range(5):
        rendered = email_service.RenderedEmail(f"Message {n}", "Text", "<p>Text</p>", "en")
        msg, mid = email_service.build_message(rendered, "person@example.org")
        results.append(email_service.send(msg, mid))
    assert [r.ok for r in results] == [True, True, True, False, False]
    assert results[-1].temporary and results[-1].error_code == "paced" and len(django_mail.outbox) == 3
