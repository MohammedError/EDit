"""Bounces and delivery proof for an authenticated SMTP relay (for example a Gmail account with an app password).

Why a relay: this PC has no reverse DNS (PTR) and no domain of its own, so Gmail and Outlook reject mail sent from it
directly. An authenticated relay sends from its provider's servers under its own SPF, DKIM and DMARC. What the
statuses mean in this mode:

- `accepted`  the relay's submission server took the message for onward delivery. It is not proof of delivery,
              and the outbox never upgrades it to `delivered` on its own.
- `bounced` / `delayed`  the relay mailbox received a delivery status notification (a bounce, RFC 3464) for the
              message. `poll_bounces` reads those over IMAP with the same account and app password, matches them
              to outbox rows by Message-ID (or the X-Pause-Ref header), records the event and suppresses the
              address after a permanent failure. Matched notifications are marked as read; nothing else in the
              mailbox is read, moved or changed.

`roundtrip` proves end to end that the relay delivers into a real mailbox: it sends a one-time code through the relay
to the relay account itself and reads it back over IMAP.
"""

import email
import imaplib
import logging
import re
import secrets
import time
from dataclasses import dataclass, field
from datetime import timedelta
from email import policy

from django.conf import settings
from django.utils import timezone

from .models import DeliveryEvent, OutboundEmail

logger = logging.getLogger(__name__)
S = OutboundEmail.Status
MESSAGE_ID = re.compile(r"<[^<>\s@]{1,200}@[^<>\s]{1,200}>")
PAUSE_REF = re.compile(r"^X-Pause-Ref:\s*([a-z_]+)-(\d+)\s*$", re.IGNORECASE | re.MULTILINE)
BOUNCE_SENDERS = ("mailer-daemon", "postmaster")


def configured():
    """A real relay with an IMAP mailbox we can read bounces from."""
    return bool(settings.EMAIL_RELAY_IMAP_HOST and settings.EMAIL_HOST_USER and settings.EMAIL_HOST_PASSWORD
                and not settings.EMAIL_TEST_MODE)


def connect():
    imap = imaplib.IMAP4_SSL(settings.EMAIL_RELAY_IMAP_HOST, settings.EMAIL_RELAY_IMAP_PORT, timeout=30)
    imap.login(settings.EMAIL_HOST_USER, settings.EMAIL_HOST_PASSWORD)
    return imap


def special_folder(imap, flag):
    r"""The mailbox name carrying an RFC 6154 special-use flag (\All, \Junk, \Sent), or None."""
    typ, rows = imap.list()
    if typ != "OK":
        return None
    for row in rows or []:
        line = row.decode("utf-8", "replace") if isinstance(row, bytes) else str(row)
        match = re.match(r'^\((?P<flags>[^)]*)\)\s+"[^"]*"\s+(?P<name>.+)$', line)
        if match and flag.lower() in match.group("flags").lower():
            return match.group("name").strip()
    return None


@dataclass
class Report:
    """What a delivery status notification says about one of our messages."""

    action: str = ""            # failed | delayed | delivered | relayed | expanded
    status: str = ""            # RFC 3463 code, for example 5.1.1
    diagnostic: str = ""
    report_id: str = ""         # the notification's own Message-ID
    message_ids: list = field(default_factory=list)
    refs: list = field(default_factory=list)   # (kind, pk) from X-Pause-Ref

    @property
    def permanent(self):
        return self.action == "failed" or self.status.startswith("5")

    @property
    def temporary(self):
        return not self.permanent and (self.action == "delayed" or self.status.startswith("4"))


def _text(part):
    try:
        payload = part.get_payload(decode=True)
    except Exception:  # noqa: BLE001 - malformed parts are skipped, never fatal
        payload = None
    if isinstance(payload, bytes):
        return payload.decode(part.get_content_charset() or "utf-8", "replace")
    return str(part.get_payload() or "")


def parse_report(raw):
    """Parse a bounce. Reads the RFC 3464 fields when present and falls back to scanning the text."""
    msg = email.message_from_bytes(raw, policy=policy.compat32)
    report = Report(report_id=str(msg.get("Message-ID", "")).strip())
    texts = []
    for part in msg.walk():
        ctype = part.get_content_type()
        if ctype == "message/delivery-status":
            blocks = part.get_payload()
            for block in blocks if isinstance(blocks, list) else []:
                report.action = report.action or str(block.get("Action", "")).strip().lower()
                report.status = report.status or str(block.get("Status", "")).strip()
                report.diagnostic = report.diagnostic or " ".join(str(block.get("Diagnostic-Code", "")).split())
        elif ctype == "message/rfc822":
            inner = part.get_payload()
            for original in inner if isinstance(inner, list) else []:
                texts.append("\n".join(f"{k}: {v}" for k, v in original.items()))
        elif not part.is_multipart():
            texts.append(_text(part))
    body = "\n".join(texts)
    own = report.report_id
    report.message_ids = [m for m in dict.fromkeys(MESSAGE_ID.findall(body)) if m != own]
    report.refs = [(kind.lower(), int(pk)) for kind, pk in PAUSE_REF.findall(body)]
    if not report.status:
        found = re.search(r"\b([245]\.\d{1,3}\.\d{1,3})\b", body)
        report.status = found.group(1) if found else ""
    if not report.action:
        lowered = body.lower()
        report.action = "delayed" if ("delay" in lowered and "will" in lowered and "retry" in lowered) else (
            "failed" if report.status.startswith("5") else "")
    if not report.diagnostic:
        found = re.search(r"(?im)^\s*(?:diagnostic-code|remote server returned)[:\s]+(.{1,250})$", body)
        report.diagnostic = " ".join(found.group(1).split()) if found else ""
    return report


def match(report):
    """The outbox row a notification is about, or None when it is not ours."""
    for kind, pk in report.refs:
        row = OutboundEmail.objects.filter(pk=pk, kind=kind).first()
        if row:
            return row
    if report.message_ids:
        return OutboundEmail.objects.filter(message_id__in=report.message_ids).first()
    return None


def apply(row, report):
    """Record the notification on the row. Idempotent per notification."""
    from .service import suppress

    ref = f"relay:{report.report_id}"[:64] if report.report_id else ""
    if ref and DeliveryEvent.objects.filter(ref=ref).exists():
        return None
    detail = f"{report.status} {report.diagnostic}".strip()[:300]
    event = "RelayBounce" if report.permanent else ("RelayDelayed" if report.temporary else "RelayReport")
    DeliveryEvent.objects.create(email=row, ref=ref, event=event, status=(report.action or "")[:20], detail=detail)
    now = timezone.now()
    rows = OutboundEmail.objects.filter(pk=row.pk)
    if report.permanent:
        rows.update(status=S.BOUNCED, last_error="bounced", last_error_detail=detail, finished_at=now, updated_at=now)
        suppress(row, f"Bounce received through the relay: {detail}")
        return S.BOUNCED
    if report.temporary:
        rows.exclude(status__in=OutboundEmail.FINAL).update(status=S.DELAYED, last_error="delayed",
                                                             last_error_detail=detail, updated_at=now)
        return S.DELAYED
    return None


def poll_bounces(limit=100, imap=None):
    """Read unread bounces from the relay mailbox and apply the ones that are about our messages."""
    if imap is None and not configured():
        return 0
    own = imap is None
    imap = imap or connect()
    applied = 0
    try:
        imap.select("INBOX")
        since = (timezone.now() - timedelta(days=4)).strftime("%d-%b-%Y")
        typ, data = imap.search(None, f'(UNSEEN SINCE {since} OR FROM "{BOUNCE_SENDERS[0]}" FROM "{BOUNCE_SENDERS[1]}")')
        numbers = (data[0] or b"").split() if typ == "OK" and data else []
        for number in numbers[-limit:]:
            typ, parts = imap.fetch(number, "(BODY.PEEK[])")
            raw = next((p[1] for p in parts or [] if isinstance(p, tuple) and len(p) > 1), None)
            if typ != "OK" or not raw:
                continue
            report = parse_report(raw)
            row = match(report)
            if row is None:
                continue  # not about one of our messages: left unread and untouched
            if apply(row, report):
                applied += 1
            imap.store(number, "+FLAGS", "\\Seen")
    finally:
        if own:
            try:
                imap.logout()
            except Exception:  # noqa: BLE001
                pass
    return applied


def find_code(imap, subject_token, *, folders, timeout=180, interval=5, pattern=r"(?<!\d)\d{6}(?!\d)"):
    """Wait until a message whose subject contains `subject_token` appears in one of `folders`; return (folder, text)."""
    deadline = time.monotonic() + timeout
    while True:
        for folder in folders:
            if not folder:
                continue
            typ, _ = imap.select(folder, readonly=True)
            if typ != "OK":
                continue
            typ, data = imap.search(None, f'(SUBJECT "{subject_token}")')
            numbers = (data[0] or b"").split() if typ == "OK" and data else []
            if numbers:
                typ, parts = imap.fetch(numbers[-1], "(BODY.PEEK[])")
                raw = next((p[1] for p in parts or [] if isinstance(p, tuple) and len(p) > 1), b"")
                msg = email.message_from_bytes(raw, policy=policy.default)
                body = msg.get_body(preferencelist=("plain",))
                text = body.get_content() if body is not None else ""
                return folder, text
        if time.monotonic() >= deadline:
            return None, ""
        time.sleep(interval)


@dataclass
class Roundtrip:
    ok: bool
    sent_to: str = ""
    folder: str = ""
    seconds: float = 0.0
    error: str = ""


def roundtrip(timeout=180):
    """Send a one-time code through the relay to its own mailbox and read it back. Records the provider as verified
    (ProviderVerification for the current fingerprint) only when the code comes back intact."""
    from django.contrib.auth.hashers import make_password

    from apps.campaigns import email_service
    from apps.campaigns.models import ProviderVerification
    from apps.campaigns.rendering import RenderedEmail
    from apps.core import audit

    if settings.EMAIL_TEST_MODE:
        return Roundtrip(False, error="EMAIL_TEST_MODE is on: nothing would leave this computer")
    if not configured():
        return Roundtrip(False, error="Relay not configured (EMAIL_HOST_USER, EMAIL_HOST_PASSWORD, EMAIL_RELAY_IMAP_HOST)")
    address = settings.EMAIL_HOST_USER.strip()
    code = f"{secrets.randbelow(10**6):06d}"
    token = f"PAUSECHECK{secrets.token_hex(4).upper()}"
    text = (f"Pause mail relay check. Code: {code}\n\nThis message was sent by the Pause platform to its own sending "
            f"mailbox to prove that real email delivery works. It can be deleted.")
    rendered = RenderedEmail(subject=f"Pause mail relay check {token}", text=text, html=f"<p>{text}</p>", language="en")
    msg, message_id = email_service.build_message(rendered, address, headers={"X-Pause-Ref": f"relaycheck-{token}"})
    started = time.monotonic()
    result = email_service.send(msg, message_id)
    if not result.ok:
        return Roundtrip(False, sent_to=address, error=f"{result.error_code}: {result.error[:300]}")
    imap = connect()
    try:
        folders = [special_folder(imap, "\\All"), "INBOX", special_folder(imap, "\\Junk")]
        folder, body = find_code(imap, token, folders=folders, timeout=timeout)
    finally:
        try:
            imap.logout()
        except Exception:  # noqa: BLE001
            pass
    seconds = round(time.monotonic() - started, 1)
    if code not in body:
        return Roundtrip(False, sent_to=address, seconds=seconds,
                         error="The relay accepted the message but it did not arrive in the mailbox in time")
    ProviderVerification.objects.create(fingerprint=email_service.provider_fingerprint(), sent_to=address,
                                        code_hash=make_password(code), verified_at=timezone.now())
    audit.record("email_provider.verified", details={"method": "relay_roundtrip", "seconds": seconds})
    return Roundtrip(True, sent_to=address, folder=(folder or "").strip('"'), seconds=seconds)
