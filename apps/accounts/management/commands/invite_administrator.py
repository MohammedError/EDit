from django.core.management.base import BaseCommand, CommandError

from apps.accounts import administrator


class Command(BaseCommand):
    help = ("Point the one existing Administrator at an email address and send it a single-use activation link (24 "
            "hours) to choose a username and password. Creates no account and grants nothing. Never prints the link.")

    def add_arguments(self, parser):
        parser.add_argument("--email", required=True)

    def handle(self, *args, **options):
        try:
            result = administrator.invite(options["email"])
        except ValueError as exc:
            raise CommandError(str(exc)) from exc
        if result is not None and result.ok:
            self.stdout.write("Invitation accepted by the mail server for delivery (link valid 24 hours, single use)")
        else:
            import re

            detail = re.sub(r"[\w.+-]+@[\w.-]+", "<address>", getattr(result, "error", "") or "")  # never print addresses
            raise CommandError(f"The mail server did not accept the invitation: {getattr(result, 'error_code', 'unknown')} {detail}")
