import sys

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from apps.core import mail_graph


class Command(BaseCommand):
    help = ("Sign the sending Outlook.com mailbox in to Microsoft Graph once (device code flow, Mail.Send only). Prints "
            "the sign-in page and a short code for the owner, waits for the sign-in, checks it is the configured "
            "mailbox and stores the token cache encrypted. Never prints a token.")

    def handle(self, *args, **options):
        cache = mail_graph.load_cache()
        app = mail_graph.public_app(cache)
        flow = app.initiate_device_flow(scopes=mail_graph.DELEGATED_SCOPES)
        if "user_code" not in flow:
            raise CommandError(f"Microsoft refused to start the sign-in: {flow.get('error')} {flow.get('error_description', '')[:300]}")
        self.stdout.write(f"SIGN_IN_PAGE {flow['verification_uri']}")
        self.stdout.write(f"SIGN_IN_CODE {flow['user_code']}")
        self.stdout.write(f"EXPIRES_IN_MINUTES {int(flow.get('expires_in', 900)) // 60}")
        sys.stdout.flush()
        result = app.acquire_token_by_device_flow(flow)
        if "access_token" not in result:
            raise CommandError(f"Sign-in did not complete: {result.get('error')} {result.get('error_description', '')[:300]}")
        signed_in = (result.get("id_token_claims") or {}).get("preferred_username", "").lower()
        expected = settings.GRAPH_SENDER.lower()
        if signed_in != expected:
            for account in app.get_accounts():
                if (account.get("username") or "").lower() != expected:
                    app.remove_account(account)
            raise CommandError("A different account signed in; it was discarded. Sign in with the sending mailbox.")
        granted = set(result.get("scope", "").lower().split())
        mail_graph.save_cache(cache, force=True)
        self.stdout.write(f"CONNECTED scopes={' '.join(sorted(granted))}")
