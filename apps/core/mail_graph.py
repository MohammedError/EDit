"""Django email backends for Microsoft Graph (no mailbox password).

GraphDelegatedBackend (below) sends from a personal Outlook.com mailbox with delegated OAuth 2.0: a public client app
registration, the Mail.Send permission only, one interactive sign-in (`manage.py graph_connect`, device code flow)
and an encrypted token cache that MSAL refreshes by itself.

GraphEmailBackend sends from a Microsoft 365 mailbox with an app registration and client credentials:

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
    """A Graph or sign-in failure. `status` is the HTTP status (None for network errors). `unknown` marks a request that
    may have reached Graph (a read timeout): it is never retried, so a message is not sent twice."""

    def __init__(self, message, *, status=None, code="", unknown=False):
        super().__init__(message)
        self.status = status
        self.code = code
        self.unknown = unknown

    @property
    def temporary(self):
        if self.unknown:
            return False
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
        content_id = ""
        if isinstance(attachment, tuple):
            filename, content, mimetype = attachment
        else:  # MIMEBase
            filename = attachment.get_filename() or "attachment"
            content, mimetype = attachment.get_payload(decode=True), attachment.get_content_type()
            content_id = (attachment.get("Content-ID") or "").strip("<> ")
        if isinstance(content, str):
            content = content.encode("utf-8")
        entry = {
            "@odata.type": "#microsoft.graph.fileAttachment",
            "name": filename,
            "contentType": mimetype or "application/octet-stream",
            "contentBytes": base64.b64encode(content).decode("ascii"),
        }
        if content_id:  # a picture the HTML shows with cid: (the logo, the course artwork)
            entry.update({"contentId": content_id, "isInline": True})
        attachments.append(entry)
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



# ---- Personal Outlook.com mailbox: delegated OAuth 2.0 ----------------------------------------------------------------

DELEGATED_SCOPES = ["Mail.Send"]
ME_SEND_URL = "https://graph.microsoft.com/v1.0/me/sendMail"
CACHE_NAME = "graph-delegated"
_AAD = b"academy-graph-token-cache"
_MAX_RETRIES = 3


def _key():
    raw = (getattr(settings, "GRAPH_TOKEN_KEY", "") or "").strip()
    value = base64.urlsafe_b64decode(raw + "=" * (-len(raw) % 4)) if raw else b""
    if len(value) != 32:
        raise GraphError("GRAPH_TOKEN_KEY is not configured", status=400, code="config")
    return value


def load_cache():
    """The MSAL token cache, decrypted from the database (empty if nobody has signed in yet)."""
    import msal
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM

    from apps.outbox.models import GraphTokenCache

    cache = msal.SerializableTokenCache()
    row = GraphTokenCache.objects.filter(name=CACHE_NAME).first()
    if row is not None:
        blob = bytes(row.ciphertext)
        cache.deserialize(AESGCM(_key()).decrypt(blob[:12], blob[12:], _AAD).decode("utf-8"))
    return cache


def save_cache(cache, force=False):
    import os

    from cryptography.hazmat.primitives.ciphers.aead import AESGCM

    from apps.outbox.models import GraphTokenCache

    if not (force or cache.has_state_changed):
        return
    nonce = os.urandom(12)
    blob = nonce + AESGCM(_key()).encrypt(nonce, cache.serialize().encode("utf-8"), _AAD)
    GraphTokenCache.objects.update_or_create(name=CACHE_NAME, defaults={"ciphertext": blob})


def public_app(cache):
    import msal

    return msal.PublicClientApplication(_setting("GRAPH_CLIENT_ID"), authority=settings.GRAPH_AUTHORITY, token_cache=cache)


def delegated_token():
    """A valid access token for the signed-in mailbox, refreshed by MSAL when needed. Raises GraphError("not_connected")
    when nobody has signed in (run manage.py graph_connect) or the sign-in was revoked."""
    with _token_lock:
        cache = load_cache()
        app = public_app(cache)
        sender = _setting("GRAPH_SENDER").lower()
        account = next((a for a in app.get_accounts() if (a.get("username") or "").lower() == sender), None)
        if account is None:
            raise GraphError("the sending mailbox is not signed in (manage.py graph_connect)", status=401, code="not_connected")
        result = app.acquire_token_silent(DELEGATED_SCOPES, account=account)
        save_cache(cache)
        if not result or "access_token" not in result:
            code = (result or {}).get("error", "not_connected")
            raise GraphError(f"token refresh failed ({code})", status=401, code=str(code)[:60])
        return result["access_token"]


class GraphDelegatedBackend(BaseEmailBackend):
    """Sends as the one signed-in Outlook.com mailbox (POST /me/sendMail). The From name comes from GRAPH_SENDER_NAME.
    Throttling (429) and server errors (5xx) are retried here with the Retry-After delay; connection failures before the
    request left are retried; a timeout after it left is reported as outcome unknown and never retried (no duplicate)."""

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
        payload = graph_payload(message)
        name = getattr(settings, "GRAPH_SENDER_NAME", "")
        if name:
            payload["message"]["from"] = {"emailAddress": {"name": name, "address": _setting("GRAPH_SENDER")}}
        refreshed = False
        for attempt in range(1, _MAX_RETRIES + 1):
            token = delegated_token()
            try:
                response = requests.post(ME_SEND_URL, json=payload, headers={"Authorization": f"Bearer {token}"},
                                         timeout=(10, 30))
            except requests.ConnectionError as exc:
                if attempt == _MAX_RETRIES:
                    raise GraphError(f"sendMail could not connect: {exc.__class__.__name__}") from None
                time.sleep(2 ** attempt)
                continue
            except requests.Timeout:
                raise GraphError("sendMail timed out after the request was sent", code="outcome_unknown", unknown=True) from None
            if response.status_code == 202:
                return
            if response.status_code == 401 and not refreshed:
                refreshed = True
                continue
            if response.status_code in (429, 500, 502, 503, 504) and attempt < _MAX_RETRIES:
                try:
                    wait = min(int(response.headers.get("Retry-After", "0")), 60)
                except ValueError:
                    wait = 0
                time.sleep(wait or 2 ** attempt)
                continue
            code = _error_code(response)
            raise GraphError(f"sendMail rejected ({response.status_code} {code})", status=response.status_code, code=code)
