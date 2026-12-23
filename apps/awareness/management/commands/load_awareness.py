from datetime import date, timedelta

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = (
        "Validate content/awareness/*.json and sync the experience record (idempotent). "
        "Use --check to validate only, without touching the database."
    )

    def add_arguments(self, parser):
        parser.add_argument("--check", action="store_true", help="Validate only; do not write to the database")

    def handle(self, check, **options):
        from apps.awareness import content

        try:
            data = content._read(content.EXPERIENCE_FILE)
            sources = content._read(content.SOURCES_FILE)
        except (OSError, ValueError) as exc:
            raise CommandError(f"Cannot read awareness content: {exc}") from exc
        errors = content.validate(data, sources)
        if errors:
            raise CommandError("Awareness content is invalid:\n  - " + "\n  - ".join(errors))

        self.stdout.write(self.style.SUCCESS(
            f"OK {data['slug']} {data['version']}: {len(data['scenes'])} scenes, {len(data['questions'])} questions, "
            f"pass mark {data['pass_mark']}, {len(sources.get('sources', []))} sources"
        ))
        reviewed = date.fromisoformat(str(data["reviewed_on"]))
        if date.today() - reviewed > timedelta(days=365):
            self.stdout.write(self.style.WARNING(f"Content was last reviewed on {reviewed}; review it against the sources."))
        self.stdout.write(
            f"Report contact: ar={settings.AWARENESS_REPORT_CONTACT_AR!r} en={settings.AWARENESS_REPORT_CONTACT_EN!r}"
        )
        if check:
            return

        from apps.awareness import services

        content.load.cache_clear()
        experience = services.current_experience()
        state = "open" if experience.is_open else "closed"
        self.stdout.write(self.style.SUCCESS(f"Synced experience {experience.slug} ({experience.content_version}, {state})"))
