from django.core.management.base import BaseCommand

from apps.core import mail_relay


class Command(BaseCommand):
    help = "Check the Google Apps Script mail relay with a signed ping. Sends no email. Prints READY <quota> or NOT_READY <reason>."

    def handle(self, *args, **options):
        state, detail = mail_relay.status()
        self.stdout.write(f"{state} {detail}")
