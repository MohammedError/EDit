from django.core.management.base import BaseCommand

from apps.core import mail_graph


class Command(BaseCommand):
    help = "Check that the sending mailbox is signed in and that a token can be obtained (sends nothing, prints no token)."

    def handle(self, *args, **options):
        try:
            mail_graph.delegated_token()
        except mail_graph.GraphError as exc:
            self.stdout.write(f"NOT_READY {exc.code}")
            return
        self.stdout.write("READY")
