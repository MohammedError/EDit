"""Microsoft Graph email backend: payload, token handling and error classification (no network)."""

import base64

import pytest
from django.core.mail import EmailMultiAlternatives

from apps.campaigns import email_service
from apps.core import mail_graph


class FakeResponse:
    def __init__(self, status, data=None):
        self.status_code = status
        self._data = data or {}

    def json(self):
        return self._data


@pytest.fixture
def graph(settings, monkeypatch):
    settings.GRAPH_TENANT_ID = "tenant-id"
    settings.GRAPH_CLIENT_ID = "client-id"
    settings.GRAPH_CLIENT_SECRET = "not-a-real-secret"
    settings.GRAPH_SENDER = "awareness@example.test"
    mail_graph._token_cache.clear()
    calls = []
    responses = []

    def post(url, **kwargs):
        calls.append((url, kwargs))
        return responses.pop(0)

    monkeypatch.setattr(mail_graph.requests, "post", post)
    return calls, responses


def message():
    msg = EmailMultiAlternatives("Subject", "plain", "EVE'S ARTS <awareness@example.test>", ["Sara <sara@example.test>"],
                                 headers={"Message-ID": "<x@example.test>", "X-Campaign": "7"})
    msg.attach_alternative("<p>html</p>", "text/html")
    msg.attach("certificate.pdf", b"%PDF-1.7", "application/pdf")
    return msg


def test_payload_uses_html_recipient_headers_and_attachments():
    body = mail_graph.graph_payload(message())
    m = body["message"]
    assert body["saveToSentItems"] is False
    assert m["body"] == {"contentType": "HTML", "content": "<p>html</p>"}
    assert m["toRecipients"] == [{"emailAddress": {"address": "sara@example.test", "name": "Sara"}}]
    assert m["internetMessageHeaders"] == [{"name": "X-Campaign", "value": "7"}]  # Message-ID is not allowed
    (attachment,) = m["attachments"]
    assert attachment["name"] == "certificate.pdf"
    assert base64.b64decode(attachment["contentBytes"]) == b"%PDF-1.7"


def test_sends_with_a_cached_token(graph):
    calls, responses = graph
    responses += [FakeResponse(200, {"access_token": "t1", "expires_in": 3600}), FakeResponse(202), FakeResponse(202)]
    backend = mail_graph.GraphEmailBackend()
    assert backend.send_messages([message(), message()]) == 2
    token_calls = [c for c in calls if "login.microsoftonline.com/tenant-id" in c[0]]
    send_calls = [c for c in calls if c[0].endswith("/users/awareness%40example.test/sendMail")]
    assert len(token_calls) == 1 and len(send_calls) == 2
    assert send_calls[0][1]["headers"]["Authorization"] == "Bearer t1"
    assert token_calls[0][1]["data"]["grant_type"] == "client_credentials"


def test_an_expired_token_is_refreshed_once(graph):
    calls, responses = graph
    responses += [FakeResponse(200, {"access_token": "old"}), FakeResponse(401),
                  FakeResponse(200, {"access_token": "new"}), FakeResponse(202)]
    assert mail_graph.GraphEmailBackend().send_messages([message()]) == 1
    assert calls[-1][1]["headers"]["Authorization"] == "Bearer new"


@pytest.mark.parametrize("status, temporary", [(429, True), (503, True), (403, False)])
def test_errors_are_classified_for_retries(graph, settings, status, temporary):
    calls, responses = graph
    responses += [FakeResponse(200, {"access_token": "t"}), FakeResponse(status, {"error": {"code": "Some"}})]
    settings.EMAIL_TEST_MODE = False
    settings.EMAIL_BACKEND = "apps.core.mail_graph.GraphEmailBackend"
    msg = message()
    result = email_service.send(msg, "<x@example.test>")
    assert result.ok is False and result.temporary is temporary
    assert result.error_code == f"graph_{status}"


def test_missing_configuration_is_a_permanent_error(settings):
    settings.GRAPH_SENDER = ""
    with pytest.raises(mail_graph.GraphError) as exc:
        mail_graph.GraphEmailBackend().send_messages([message()])
    assert exc.value.temporary is False


def test_the_provider_fingerprint_changes_with_the_graph_app(settings):
    settings.GRAPH_CLIENT_ID = "a"
    first = email_service.provider_fingerprint()
    settings.GRAPH_CLIENT_ID = "b"
    assert email_service.provider_fingerprint() != first
