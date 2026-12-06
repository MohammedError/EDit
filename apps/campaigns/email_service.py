"""Provider-agnostic email transport.

Any Django email backend works (SMTP, or any django-anymail ESP). Test mode routes everything to a sandbox backend.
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


def pilot_blocked(address):
    """True when real sending must not reach this address.

    Test mode never blocks (everything stays in the sandbox). With real sending, only addresses or @domains on
    EMAIL_PILOT_RECIPIENTS get through; an empty list blocks everyone unless EMAIL_ALLOW_ALL_RECIPIENTS is true,
    so a forgotten setting can never open sending to all employees.
    """
    if settings.EMAIL_TEST_MODE:
        return False
    allowed = settings.EMAIL_PILOT_RECIPIENTS
    if not allowed:
        return not settings.EMAIL_ALLOW_ALL_RECIPIENTS
    address = (address or "").strip().lower()
    return not any(address == entry or (entry.startswith("@") and address.endswith(entry)) for entry in allowed)


@dataclass
class SendResult:
    ok: bool
    provider_message_id: str = ""
    temporary: bool = False
    error_code: str = ""
    error: str = ""


def build_message(rendered, to_address, *, headers=None):
    """Exactly one recipient per message: no To/Cc/Bcc lists, so addresses are never exposed to each other."""
    domain = settings.DEFAULT_FROM_EMAIL.rsplit("@", 1)[-1].strip("> ") or "academy.local"
    message_id = make_msgid(domain=domain)
    msg = EmailMultiAlternatives(
        subject=rendered.subject,
        body=rendered.text,
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=[to_address],
        headers={"Message-ID": message_id, "Auto-Submitted": "auto-generated", **(headers or {})},
    )
    msg.attach_alternative(rendered.html, "text/html")
    return msg, message_id


def send(msg, message_id, connection=None):
    from anymail.exceptions import AnymailAPIError, AnymailError, AnymailInvalidAddress, AnymailRecipientsRefused

    from apps.core.mail_graph import GraphError

    if any(pilot_blocked(address) for address in msg.recipients()):
        return SendResult(False, temporary=False, error_code="pilot_blocked",
                          error="Recipient is not on EMAIL_PILOT_RECIPIENTS (pilot mode); nothing was sent")
    try:
        msg.connection = connection or open_connection()
        sent = msg.send()
    except smtplib.SMTPRecipientsRefused as exc:
        codes = [code for code, _ in exc.recipients.values()]
        temporary = all(400 <= code < 500 for code in codes)
        return SendResult(False, temporary=temporary, error_code="recipient_refused", error=str(exc)[:2000])
    except (smtplib.SMTPServerDisconnected, smtplib.SMTPConnectError, socket.timeout, ConnectionError) as exc:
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
    except AnymailError as exc:
        return SendResult(False, temporary=False, error_code="provider_config", error=str(exc)[:2000])
    except OSError as exc:
        return SendResult(False, temporary=True, error_code="network", error=str(exc)[:2000])
    if not sent:
        return SendResult(False, temporary=True, error_code="not_accepted", error="Backend reported 0 messages sent")
    status = getattr(msg, "anymail_status", None)
    provider_id = (getattr(status, "message_id", None) or message_id) if status else message_id
    return SendResult(True, provider_message_id=str(provider_id)[:255])
