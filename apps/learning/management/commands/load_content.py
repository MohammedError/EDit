from django.core.management.base import BaseCommand, CommandError

from apps.learning.content_loader import ContentError, load_program, program_directories


class Command(BaseCommand):
    help = "Validate and load all programs under content/ (idempotent). Use --publish to make them visible."

    def add_arguments(self, parser):
        parser.add_argument("--publish", action="store_true")
        parser.add_argument("--check", action="store_true", help="Validate only; do not write to the database")

    def handle(self, publish, check, **options):
        from apps.learning.content_loader import read_program

        for directory in program_directories():
            try:
                if check:
                    read_program(directory)
                    self.stdout.write(self.style.SUCCESS(f"OK {directory.name}"))
                else:
                    program = load_program(directory, publish=True if publish else None)
                    self.stdout.write(self.style.SUCCESS(f"Loaded {program.slug} ({program.lessons().count()} lessons)"))
            except ContentError as exc:
                raise CommandError(str(exc)) from exc
