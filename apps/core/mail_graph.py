"""Django email backend for Microsoft 365 through Microsoft Graph (no mailbox password).

Exchange Online is retiring Basic authentication for SMTP AUTH, so the platform sends through Graph with an app
registration instead (OAuth 2.0 client credentials):

    EMAIL_BACKEND=apps.core.mail_graph.GraphEmailBackend
    GRAPH_TENANT_ID=<directory (tenant) id>
    GRAPH_CLIENT_ID=<application (client) id>
    GRAPH_CLIENT_SECRET=<client secret value>      # server env file only, never in git
    GRAPH_SENDER=awareness@company.example         # the mailbox the messages come from

The app needs the Mail.Send application permission, limited to the sending mailbox (an Exchange application access
policy or RBAC for Applications), so it cannot send as anyone else. See docs/architecture/deployment-plan.md.
"""

import base64
import threading
import time

import requests
from django.conf import settings
from django.core.mail.backends.base import BaseEmailBackend

TOKEN_URL = "https://login.microsoftonline.com/{tenant}/oauth2/v2.0/token"
SEND_URL = "https://graph.microsoft.com/v1.0/users/{sender}/sendMail"
SCOPE = "https://graph.microsoft.com/.default"
TIMEOUT = 20
# Graph accepts only custom headers that start with "X-" (and limits their size); the rest are dropped.
_HEADER_LIMIT = 5

_token_lock = threading.Lock()
_token_cache = {}


class GraphError(Exception):
    """A Graph or sign-in failure. `status` is the HTTP status (None for network errors)."""

    def __init__(self, message, *, status=None, code=""):
        super().__init__(message)
        self.status = status
        self.code = code

    @property
    def temporary(self):
        return self.status is None or self.status == 429 or self.status >= 500


def _setting(name):
    value = getattr(settings, name, "")
    if not value:
        raise GraphError(f"{name} is not configured", status=400, code="config")
    return value


def _token():
    tenant, client = _setting("GRAPH_TENANT_ID"), _setting("GRAPH_CLIENT_ID")
    key = (tenant, client)
    with _token_lock:
        cached = _token_cache.get(key)
        if cached and cached[1] - 120 > time.time():
            return cached[0]
        try:
            response = requests.post(TOKEN_URL.format(tenant=tenant), timeout=TIMEOUT, data={
                "client_id": client,
                "client_secret": _setting("GRAPH_CLIENT_SECRET"),
                "scope": SCOPE,
                "grant_type": "client_credentials",
            })
        except requests.RequestException as exc:
            raise GraphError(f"token request failed: {exc.__class__.__name__}") from None
        if response.status_code != 200:
            code = _error_code(response)
            raise GraphError(f"token request rejected ({response.status_code} {code})", status=response.status_code, code=code)
        data = response.json()
        _token_cache[key] = (data["access_token"], time.time() + int(data.get("expires_in", 3600)))
        return data["access_token"]


def _error_code(response):
    try:
        data = response.json()
    except ValueError:
        return ""
    error = data.get("error")
    if isinstance(error, dict):
        return str(error.get("code", ""))[:60]
    return str(error or "")[:60]


def _address(value):
    from email.utils import parseaddr

    name, address = parseaddr(value)
    entry = {"emailAddress": {"address": address}}
    if name:
        entry["emailAddress"]["name"] = name
    return entry


def graph_payload(message):
    """Translate a Django EmailMessage/EmailMultiAlternatives into a Graph sendMail body."""
    html = next((content for content, mimetype in getattr(message, "alternatives", []) if mimetype == "text/html"), None)
    body = {"contentType": "HTML", "content": html} if html is not None else {"contentType": "Text", "content": message.body}
    payload = {
        "subject": message.subject,
        "body": body,
        "toRecipients": [_address(a) for a in message.to],
    }
    if message.cc:
        payload["ccRecipients"] = [_address(a) for a in message.cc]
    if message.bcc:
        payload["bccRecipients"] = [_address(a) for a in message.bcc]
    if message.reply_to:
        payload["replyTo"] = [_address(a) for a in message.reply_to]
    headers = [{"name": k, "value": str(v)[:900]} for k, v in (message.extra_headers or {}).items()
               if k.lower().startswith("x-")][:_HEADER_LIMIT]
    if headers:
        payload["internetMessageHeaders"] = headers
    attachments = []
    for attachment in message.attachments:
        if isinstance(attachment, tuple):
            filename, content, mimetype = attachment
        else:  # MIMEBase
            filename = attachment.get_filename() or "attachment"
            content, mimetype = attachment.get_payload(decode=True), attachment.get_content_type()
        if isinstance(content, str):
            content = content.encode("utf-8")
        attachments.append({
            "@odata.type": "#microsoft.graph.fileAttachment",
            "name": filename,
            "contentType": mimetype or "application/octet-stream",
            "contentBytes": base64.b64encode(content).decode("ascii"),
        })
    if attachments:
        payload["attachments"] = attachments
    return {"message": payload, "saveToSentItems": False}


class GraphEmailBackend(BaseEmailBackend):
    def send_messages(self, email_messages):
        sent = 0
        for message in email_messages:
            if not message.recipients():
                continue
            try:
                self._send(message)
            except GraphError:
                if not self.fail_silently:
                    raise
                continue
            sent += 1
        return sent

    def _send(self, message):
        sender = _setting("GRAPH_SENDER")
        for attempt in (1, 2):
            token = _token()
            try:
                response = requests.post(
                    SEND_URL.format(sender=requests.utils.quote(sender)),
                    json=graph_payload(message),
                    headers={"Authorization": f"Bearer {token}"},
                    timeout=TIMEOUT,
                )
            except requests.RequestException as exc:
                raise GraphError(f"sendMail failed: {exc.__class__.__name__}") from None
            if response.status_code == 202:
                return
            if response.status_code == 401 and attempt == 1:
                _token_cache.clear()  # expired or revoked token: get a new one once
                continue
            code = _error_code(response)
            raise GraphError(f"sendMail rejected ({response.status_code} {code})", status=response.status_code, code=code)
