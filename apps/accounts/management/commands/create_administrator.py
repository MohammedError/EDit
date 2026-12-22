"""Create the academy's one Administrator, once.

    python manage.py create_administrator --email someone@example.com --file /secrets/admin-access.txt

Refuses if an Administrator exists. The password is generated here (24 random characters), written only to the file
named (which should live outside the repository; build/ is git-ignored) and never printed.
"""

import os
import secrets
import string

from django.contrib.auth.models import Group
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from apps.accounts.models import User
from apps.accounts.roles import SYSTEM_ADMIN
from apps.core import audit


class Command(BaseCommand):
    help = "Create the one Administrator (only if none exists). The password goes to a file, never to the screen."

    def add_arguments(self, parser):
        parser.add_argument("--email", required=True)
        parser.add_argument("--name", default="Administrator")
        parser.add_argument("--file", required=True, help="where the sign-in details are written")

    @transaction.atomic
    def handle(self, email, name, file, **options):
        if User.objects.filter(is_superuser=True).exists():
            raise CommandError("An Administrator already exists. There can only be one; nothing was changed.")
        alphabet = string.ascii_letters + string.digits
        password = "".join(secrets.choice(alphabet) for _ in range(24))
        user = User.objects.create_superuser(email=email, password=password, full_name=name)
        user.groups.add(Group.objects.get(name=SYSTEM_ADMIN))
        audit.record("auth.administrator_created", actor=user)
        os.makedirs(os.path.dirname(file) or ".", exist_ok=True)
        with open(file, "w", encoding="utf-8") as out:
            out.write(f"EVE'S ARTS Academy: Administrator\n\nEmail     {user.email}\nPassword  {password}\n\n"
                      "Keep this file private. Change the password after the first sign-in if you like.\n")
        os.chmod(file, 0o600)
        password = None
        self.stdout.write(f"Administrator created: {user.email}. Sign-in details written to {file}.")
