from django.contrib.auth.models import Group
from django.core.management.base import BaseCommand, CommandError

from apps.accounts.models import User
from apps.accounts.roles import LEGACY_ROLE_NAMES, ROLE_PERMISSIONS


class Command(BaseCommand):
    help = "Assign a management role to an existing user: assign_role <email> <role>"

    def add_arguments(self, parser):
        parser.add_argument("email")
        parser.add_argument("role", choices=sorted(set(ROLE_PERMISSIONS) | set(LEGACY_ROLE_NAMES)))

    def handle(self, email, role, **options):
        role = LEGACY_ROLE_NAMES.get(role, role)
        try:
            user = User.objects.get(email__iexact=email)
        except User.DoesNotExist as exc:
            raise CommandError(f"No user with email {email}") from exc
        user.groups.add(Group.objects.get(name=role))
        self.stdout.write(self.style.SUCCESS(f"{user.email} now has role {role}"))
