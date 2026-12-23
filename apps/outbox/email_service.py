"""Provider-agnostic email transport.

Any Django email backend works (SMTP, or any django-anymail ESP). Test mode routes everything to a sandbox backend.
The Academy sends only individual transactional messages, each to the one person it concerns: confirming an address,
recovering a password, a sign-in code, the welcome after confirmation and a certificate notice. It has no lists,
campaigns or broadcasts.
"""

import hashlib
import smtplib
import socket
from dataclasses import dataclass
from email.utils import make_msgid

from django.conf import settings
from django.core.mail import EmailMultiAlternatives, get_connection


def active_backend():
    return settings.EMAIL_TEST_BACKEND if settings.EMAIL_TEST_MODE else settings.EMAIL_BACKEND


def open_connection():
    if settings.EMAIL_TEST_MODE:
        kwargs = {}
        if settings.EMAIL_TEST_BACKEND.endswith("smtp.EmailBackend"):
            kwargs = {
                "host": settings.EMAIL_TEST_HOST,
                "port": settings.EMAIL_TEST_PORT,
                "username": "",
                "password": "",
                "use_tls": False,
                "use_ssl": False,
            }
        return get_connection(settings.EMAIL_TEST_BACKEND, fail_silently=False, **kwargs)
    return get_connection(settings.EMAIL_BACKEND, fail_silently=False)


def provider_fingerprint():
    """Identifies the real provider configuration (never contains secrets in clear)."""
    raw = "|".join(
        [settings.EMAIL_BACKEND, settings.EMAIL_HOST, str(settings.EMAIL_PORT), settings.EMAIL_HOST_USER, settings.DEFAULT_FROM_EMAIL,
         settings.GRAPH_TENANT_ID, settings.GRAPH_CLIENT_ID, settings.GRAPH_SENDER]
        # A second route is part of the configuration only when one is set, so adding none changes nothing.
        + ([settings.EMAIL_FALLBACK_BACKEND, settings.RELAY_URL] if settings.EMAIL_FALLBACK_BACKEND else [])
    )
    return hashlib.sha256(raw.encode()).hexdigest()


def provider_verified():
    from .models import ProviderVerification

    return ProviderVerification.objects.filter(fingerprint=provider_fingerprint(), verified_at__isnull=False).exists()


def can_send_for_real():
    """Real (non-sandbox) sending requires test mode OFF and a verified provider."""
    return not settings.EMAIL_TEST_MODE and provider_verified()


def sending_allowed():
    return settings.EMAIL_TEST_MODE or provider_verified()


@dataclass
class RenderedEmail:
    subject: str
    text: str
    html: str
    language: str


@dataclass
class SendResult:
    ok: bool
    provider_message_id: str = ""
    temporary: bool = False
    error_code: str = ""
    error: str = ""


SENDER_NAMES = {"ar": "أكاديمية فنون حواء", "en": "EVES ARTS Academy"}


def sender(language):
    """The configured address under a display name in the reader's language. The address itself never changes."""
    from email.utils import formataddr, parseaddr

    name, address = parseaddr(settings.DEFAULT_FROM_EMAIL)
    if address and settings.EMAIL_SENDER_NAME:  # one name for every reader, as the sending provider has it verified
        return formataddr((settings.EMAIL_SENDER_NAME, address))
    if not address or language not in SENDER_NAMES:
        return settings.DEFAULT_FROM_EMAIL
    return formataddr((SENDER_NAMES[language], address))


def build_message(rendered, to_address, *, headers=None):
    """Exactly one recipient per message: no To/Cc/Bcc lists, so addresses are never exposed to each other."""
    domain = settings.DEFAULT_FROM_EMAIL.rsplit("@", 1)[-1].strip("> ") or "academy.local"
    message_id = make_msgid(domain=domain)
    msg = EmailMultiAlternatives(
        subject=" ".join(rendered.subject.split()),  # one line: copy written as short lines never breaks a header
        body=rendered.text,
        from_email=sender(getattr(rendered, "language", "")),
        to=[to_address],
        headers={"Message-ID": message_id, "Auto-Submitted": "auto-generated", **(headers or {})},
        # Replies reach a mailbox someone reads, also when the sending address is the provider's authenticated one.
        reply_to=[settings.EMAIL_REPLY_TO] if settings.EMAIL_REPLY_TO else None,
    )
    msg.attach_alternative(rendered.html, "text/html")
    return msg, message_id


def attach_inline(msg, images):
    """Pictures the HTML shows with cid: links. With nothing else attached they travel as multipart/related, so mail
    programs treat them as part of the message and not as files to download."""
    from email.mime.image import MIMEImage

    if images and not msg.attachments:
        msg.mixed_subtype = "related"
    for cid, content in images:
        part = MIMEImage(content, "png")
        part.add_header("Content-ID", f"<{cid}>")
        part.add_header("Content-Disposition", "inline", filename=f"{cid}.png")
        msg.attach(part)


def _paced():
    """A steady pace for the mail server, so the Academy never sends in bursts: at most EMAIL_HOURLY_LIMIT messages in
    any clock hour. Gmail restricted the sending account on 2026-12-23 after test bursts of 16 and 17 messages an hour.
    Over the limit a message is refused as temporary: the outbox retries it later, and account emails can be requested
    again."""
    from django.core.cache import cache
    from django.utils import timezone

    if settings.EMAIL_TEST_MODE:
        return True
    now = timezone.now()
    # The day limit keeps the Academy inside the provider's free plan (Brevo Free: 300 a day); the hour limit spreads it.
    for limit, key, ttl in ((int(getattr(settings, "EMAIL_DAILY_LIMIT", 0) or 0), "mail-day:" + now.strftime("%Y%m%d"), 90000),
                            (int(getattr(settings, "EMAIL_HOURLY_LIMIT", 0) or 0), "mail-hour:" + now.strftime("%Y%m%d%H"), 3700)):
        if not limit:
            continue
        cache.add(key, 0, ttl)
        try:
            used = cache.incr(key)
        except ValueError:
            cache.set(key, 1, ttl)
            used = 1
        if used > limit:
            return False
    return True


# Failures where the first route certainly accepted nothing, so trying the second route cannot send a message twice:
# the server refused in words (an SMTP reply code), sign-in failed, or the connection never opened.
_SAFE_TO_FAIL_OVER = ("smtp_", "connect_refused", "provider_config", "relay_")


def send(msg, message_id, connection=None):
    """Hand one message to the mail server and report exactly what happened. When the main route refuses and
    EMAIL_FALLBACK_BACKEND is set, the message goes once through that second route instead."""
    if not _paced():
        return SendResult(False, temporary=True, error_code="paced", error="Hourly sending limit reached; retried later")
    result = _send_once(msg, message_id, connection or open_connection())
    fallback = settings.EMAIL_FALLBACK_BACKEND
    if (not result.ok and fallback and not settings.EMAIL_TEST_MODE and connection is None
            and result.error_code.startswith(_SAFE_TO_FAIL_OVER)):
        second = _send_once(msg, message_id, get_connection(fallback, fail_silently=False))
        if second.ok:
            return second
        second.error = f"main route {result.error_code}; second route {second.error}"[:2000]
        return second
    return result


def _send_once(msg, message_id, connection):
    from anymail.exceptions import AnymailAPIError, AnymailError, AnymailInvalidAddress, AnymailRecipientsRefused

    from apps.core.mail_graph import GraphError
    from apps.core.mail_relay import RelayError

    try:
        msg.connection = connection
        sent = msg.send()
    except smtplib.SMTPRecipientsRefused as exc:
        codes = [code for code, _ in exc.recipients.values()]
        temporary = all(400 <= code < 500 for code in codes)
        return SendResult(False, temporary=temporary, error_code="recipient_refused", error=str(exc)[:2000])
    except (smtplib.SMTPConnectError, ConnectionRefusedError) as exc:
        return SendResult(False, temporary=True, error_code="connect_refused", error=str(exc)[:2000])
    except (smtplib.SMTPServerDisconnected, socket.timeout, ConnectionError) as exc:
        return SendResult(False, temporary=True, error_code="connection", error=str(exc)[:2000])
    except smtplib.SMTPResponseException as exc:
        return SendResult(False, temporary=400 <= exc.smtp_code < 500, error_code=f"smtp_{exc.smtp_code}", error=str(exc)[:2000])
    except (AnymailRecipientsRefused, AnymailInvalidAddress) as exc:
        return SendResult(False, temporary=False, error_code="recipient_refused", error=str(exc)[:2000])
    except AnymailAPIError as exc:
        status = getattr(exc, "status_code", None)
        temporary = status is None or status == 429 or status >= 500
        return SendResult(False, temporary=temporary, error_code=f"api_{status or 'error'}", error=str(exc)[:2000])
    except GraphError as exc:
        if exc.code in {"ErrorInvalidRecipients", "ErrorInvalidUser"}:
            return SendResult(False, temporary=False, error_code="recipient_refused", error=str(exc)[:2000])
        code = f"graph_{exc.status or 'network'}"
        return SendResult(False, temporary=exc.temporary, error_code=code, error=str(exc)[:2000])
    except RelayError as exc:
        if exc.code == "recipient_refused":
            return SendResult(False, temporary=False, error_code="recipient_refused", error=str(exc)[:2000])
        return SendResult(False, temporary=exc.temporary, error_code=f"relay_{exc.code}", error=str(exc)[:2000])
    except AnymailError as exc:
        return SendResult(False, temporary=False, error_code="provider_config", error=str(exc)[:2000])
    except OSError as exc:
        return SendResult(False, temporary=True, error_code="network", error=str(exc)[:2000])
    if not sent:
        return SendResult(False, temporary=True, error_code="not_accepted", error="Backend reported 0 messages sent")
    status = getattr(msg, "anymail_status", None)
    provider_id = (getattr(status, "message_id", None) or message_id) if status else message_id
    return SendResult(True, provider_message_id=str(provider_id)[:255])
