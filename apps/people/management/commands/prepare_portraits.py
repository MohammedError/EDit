"""Import and prepare employee portraits from a folder the Administrator provides (apps/people/portraits.py).

    python manage.py prepare_portraits <folder> --manifest <file.csv> [--dry-run] [--report <file.md>]
    python manage.py prepare_portraits --regenerate

The manifest is UTF-8 CSV with the columns email, file, visibility (hidden, academy or public) and consent_note.
An address that does not match an employee record exactly is reported and skipped, never guessed. The files in the
folder are only read, never changed. Every import is unapproved until the Administrator approves it in the admin.
"""

import csv
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError

from apps.people import portraits
from apps.people.models import Employee, Portrait


class Command(BaseCommand):
    help = "Import employee portraits from a folder with a consent manifest, or regenerate the derivatives"

    def add_arguments(self, parser):
        parser.add_argument("folder", nargs="?")
        parser.add_argument("--manifest")
        parser.add_argument("--dry-run", action="store_true")
        parser.add_argument("--report", help="write the quality inventory as Markdown to this path")
        parser.add_argument("--regenerate", action="store_true", help="make every derivative again from its original")

    def handle(self, *args, folder=None, manifest=None, dry_run=False, report=None, regenerate=False, **options):
        if regenerate:
            for portrait in Portrait.objects.all():
                portraits.regenerate(portrait)
            self.stdout.write(f"regenerated {Portrait.objects.count()}")
            return
        if not folder or not manifest:
            raise CommandError("a folder and --manifest are both needed")
        base = Path(folder)
        rows, lines = [], ["| employee | file | visibility | size | findings | result |", "|---|---|---|---|---|---|"]
        with open(manifest, encoding="utf-8-sig", newline="") as handle:
            for row in csv.DictReader(handle):
                email = (row.get("email") or "").strip().lower()
                visibility = (row.get("visibility") or "hidden").strip().lower()
                if visibility not in Portrait.Visibility.values:
                    visibility = Portrait.Visibility.HIDDEN
                employee = Employee.objects.filter(email__iexact=email).first() if email else None
                path = base / (row.get("file") or "").strip()
                if employee is None:
                    rows.append((email, path.name, visibility, "", [], "no matching employee record: skipped"))
                    continue
                if not path.is_file():
                    rows.append((employee.full_name, path.name, visibility, "", [], "file not found: skipped"))
                    continue
                raw = path.read_bytes()
                try:
                    found = portraits.assess(raw)
                except Exception as exc:  # noqa: BLE001 - an unreadable file is reported, never half imported
                    rows.append((employee.full_name, path.name, visibility, "", [], f"not an image: {type(exc).__name__}"))
                    continue
                result = "checked only (dry run)"
                if not dry_run:
                    _, changed = portraits.store(employee, raw, path.name, visibility, row.get("consent_note") or "")
                    result = "imported, waiting for approval" if changed else "unchanged"
                if visibility != Portrait.Visibility.HIDDEN and not (row.get("consent_note") or "").strip():
                    result += "; no consent note, so it cannot be approved until one is added"
                rows.append((employee.full_name, path.name, visibility, f'{found["width"]}x{found["height"]}', found["flags"], result))
        for name, file, visibility, size, flags, result in rows:
            self.stdout.write(f"{name} | {file} | {visibility} | {size} | {' '.join(flags) or 'no findings'} | {result}")
            lines.append(f"| {name} | {file} | {visibility} | {size} | {' '.join(flags) or 'no findings'} | {result} |")
        if report:
            Path(report).write_text("# Portrait inventory\n\n" + "\n".join(lines) + "\n", encoding="utf-8")
