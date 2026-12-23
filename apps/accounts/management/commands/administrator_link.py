from django.core.management.base import BaseCommand, CommandError
from django.urls import reverse

from apps.accounts import administrator
from apps.accounts.models import AdminLink
from apps.core import audit
from apps.core.site import site_url


class Command(BaseCommand):
    help = ("Issue the Administrator's single-use activation link (24 hours) without email, for when the mail server is "
            "unavailable. Writes only the link to standard output: redirect it into a file on the hosting computer "
            "and never into a log or a chat. A newer link or email invitation cancels this one.")

    def handle(self, *args, **options):
        user = administrator.administrator()
        if user is None:
            raise CommandError("There is no Administrator")
        token = administrator._issue(user, AdminLink.Purpose.ACTIVATE)
        audit.record("admin.invitation_issued_locally", target=user, details={"expires_hours": 24})
        self.stdout.write(site_url() + reverse("admin_activate", args=[token]))
