"""Fictitious demo data for local development and staging. Refuses to run unless DEBUG is on or --force is given."""

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from apps.accounts.models import User
from apps.accounts.roles import ACADEMY_ADMIN, sync_roles
from apps.people.models import Branch, Department, Employee, EmployeeGroup

DEMO = [
    ("نورة العتيبي", "nora.demo@example.com", "ar", "الموارد البشرية", "الرياض"),
    ("فهد القحطاني", "fahad.demo@example.com", "ar", "المالية", "الرياض"),
    ("ريم الشهري", "reem.demo@example.com", "ar", "التسويق", "جدة"),
    ("James Carter", "james.demo@example.com", "en", "Finance", "Jeddah"),
    ("Priya Nair", "priya.demo@example.com", "en", "Marketing", "Riyadh"),
    ("خالد الدوسري", "khaled.demo@example.com", "ar", "العمليات", "الدمام"),
]


class Command(BaseCommand):
    help = "Create fictitious demo employees (example.com) and a demo admin. Never use real people."

    def add_arguments(self, parser):
        parser.add_argument("--admin-password", required=True)
        parser.add_argument("--force", action="store_true")

    def handle(self, admin_password, force, **options):
        if not settings.DEBUG and not force:
            raise CommandError("Refusing to seed demo data outside DEBUG without --force")
        sync_roles()
        admin, created = User.objects.get_or_create(
            email="academy.admin@example.com", defaults={"full_name": "مسؤول الأكاديمية", "preferred_language": "ar"}
        )
        if created:
            admin.set_password(admin_password)
            admin.save()
        from django.contrib.auth.models import Group

        admin.groups.add(Group.objects.get(name=ACADEMY_ADMIN))
        pilot, _ = EmployeeGroup.objects.get_or_create(name="Pilot")
        for name, email, lang, dept, branch in DEMO:
            emp, _ = Employee.objects.update_or_create(
                email=email,
                defaults={
                    "full_name": name,
                    "preferred_language": lang,
                    "department": Department.objects.get_or_create(name=dept)[0],
                    "branch": Branch.objects.get_or_create(name=branch)[0],
                },
            )
            emp.groups.add(pilot)
        self.stdout.write(self.style.SUCCESS(f"Demo data ready. Admin: {admin.email}"))
