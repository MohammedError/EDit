"""A Django email backend that sends through a Google Apps Script web app (MailApp) on the Academy's Google account.

Why it exists: every free sending service requires a domain the sender owns, and Microsoft no longer lets a personal
Outlook account register the app that programmatic sending needs. Google's own MailApp sends from the Google account
itself, signed by Google for that address (SPF and DKIM aligned), within the account's free quota (100 recipients a day
for a consumer account). The script is deploy/academy/mail-relay/Code.gs.

    RELAY_URL=https://script.google.com/macros/s/<deployment id>/exec
    RELAY_KEY=<at least 32 random characters, the same value as the script property RELAY_KEY>   # env file only

Each request is signed (HMAC-SHA256 over the exact payload, with a timestamp), so only the Academy can use the relay,
and carries the message's own Message-ID: the script remembers it for six hours under a lock, so a retry after a
timeout never sends the same message twice. That is also why this backend may retry: a repeat is answered as a
duplicate instead of being sent again.
"""

import base64
import hashlib
import hmac
import json
import time
from email.utils import parseaddr

import requests
from django.conf import settings
from django.core.mail.backends.base import BaseEmailBackend

ATTEMPTS = 3
TIMEOUT = (10, 90)  # connect, read: MailApp can take a while with attachments


class RelayError(Exception):
    def __init__(self, message, *, code="error", temporary=False):
        super().__init__(message)
        self.code = code
        self.temporary = temporary


def _sign(payload):
    key = settings.RELAY_KEY
    if not settings.RELAY_URL or len(key) < 32:
        raise RelayError("RELAY_URL and RELAY_KEY (32 characters or more) are required", code="config")
    return hmac.new(key.encode(), payload.encode(), hashlib.sha256).hexdigest()


def _parts(message):
    parts = []
    for attachment in message.attachments:
        cid = ""
        if isinstance(attachment, tuple):
            filename, content, mimetype = attachment
        else:  # MIMEBase
            filename = attachment.get_filename() or "attachment"
            content, mimetype = attachment.get_payload(decode=True), attachment.get_content_type()
            cid = (attachment.get("Content-ID") or "").strip("<> ")
        if isinstance(content, str):
            content = content.encode("utf-8")
        parts.append({"name": filename, "type": mimetype or "application/octet-stream",
                      "data": base64.b64encode(content).decode("ascii"), "cid": cid})
    return parts


def relay_payload(message):
    """One message, one recipient: the Academy never sends lists."""
    recipients = list(message.to) + list(message.cc) + list(message.bcc)
    if len(recipients) != 1:
        raise RelayError("The relay sends to exactly one recipient", code="invalid")
    html = next((content for content, mimetype in getattr(message, "alternatives", []) if mimetype == "text/html"), "")
    name = parseaddr(message.from_email or "")[0] or settings.GRAPH_SENDER_NAME
    headers = message.extra_headers or {}
    return {
        "id": str(headers.get("Message-ID") or headers.get("Message-Id") or "").strip("<> ")[:200],
        "to": recipients[0],
        "subject": message.subject,
        "text": message.body,
        "html": html,
        "name": name,
        "replyTo": message.reply_to[0] if message.reply_to else "",
        "parts": _parts(message),
    }


def call(body):
    """POST one signed request and return the script's JSON answer. Retries only what is safe to repeat."""
    body = dict(body, ts=int(time.time()))
    payload = json.dumps(body, ensure_ascii=True, separators=(",", ":"))  # ASCII: the script signs the same bytes
    envelope = json.dumps({"payload": payload, "sig": _sign(payload)})
    last = None
    for attempt in range(ATTEMPTS):
        if attempt:
            time.sleep(2 ** attempt)
        try:
            # Apps Script answers a POST with a redirect to the result, which is fetched with GET (requests does this).
            response = requests.post(settings.RELAY_URL, data=envelope, timeout=TIMEOUT,
                                     headers={"Content-Type": "application/json"})
        except requests.RequestException as exc:
            last = RelayError(f"Relay unreachable: {type(exc).__name__}", code="network", temporary=True)
            continue
        if response.status_code == 429 or response.status_code >= 500:
            last = RelayError(f"Relay answered {response.status_code}", code=f"http_{response.status_code}", temporary=True)
            continue
        try:
            answer = response.json()
        except ValueError:
            # A Google sign-in or error page instead of JSON: the deployment is not public or no longer exists.
            raise RelayError(f"Relay answered {response.status_code} without JSON", code="deployment") from None
        if answer.get("ok"):
            return answer
        code = str(answer.get("code") or "error")
        raise RelayError(f"Relay refused: {code}", code=code, temporary=code in {"quota", "busy", "error"})
    raise last


class AppsScriptBackend(BaseEmailBackend):
    def send_messages(self, email_messages):
        sent = 0
        for message in email_messages:
            try:
                call(relay_payload(message))
                sent += 1
            except RelayError:
                if not self.fail_silently:
                    raise
        return sent


def status():
    """('READY', remaining quota) or ('NOT_READY', reason). Sends nothing."""
    try:
        answer = call({"ping": True})
    except RelayError as exc:
        return "NOT_READY", exc.code
    return "READY", answer.get("remaining")
