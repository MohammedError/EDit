"""Prove that real email delivery works through the configured authenticated relay.

    python manage.py verify_mail_relay

Sends a one-time code through the relay (EMAIL_HOST, EMAIL_HOST_USER, EMAIL_HOST_PASSWORD) to the relay account
itself, reads it back over IMAP (EMAIL_RELAY_IMAP_HOST) and, only if the code arrives, records the provider as
verified, which is what allows the outbox to send for real. Prints where the message was found and how long it took.
Never prints the password or the code.
"""

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from apps.outbox import relay


class Command(BaseCommand):
    help = "Send a code through the mail relay to its own mailbox and read it back over IMAP (marks the relay verified)."

    def add_arguments(self, parser):
        parser.add_argument("--timeout", type=int, default=180, help="seconds to wait for the message (default 180)")

    def handle(self, *args, timeout, **options):
        self.stdout.write(f"Relay: {settings.EMAIL_HOST}:{settings.EMAIL_PORT} (TLS {settings.EMAIL_USE_TLS}), "
                          f"IMAP {settings.EMAIL_RELAY_IMAP_HOST or '-'}")
        try:
            result = relay.roundtrip(timeout=timeout)
        except Exception as exc:  # noqa: BLE001 - report the class of failure (an IMAP login error, a timeout ...)
            raise CommandError(f"Relay check failed: {type(exc).__name__}: {str(exc)[:200]}") from exc
        if not result.ok:
            raise CommandError(f"Relay check failed: {result.error}")
        self.stdout.write(self.style.SUCCESS(
            f"Delivered: the code came back from the relay mailbox ({result.folder}) after {result.seconds} s. "
            f"The relay is now verified for real sending."))
