"""Import and prepare employee portraits from a folder the Administrator provides (apps/people/portraits.py).

    python manage.py prepare_portraits <folder> --preview <out folder>
    python manage.py prepare_portraits <folder> --manifest <file.csv> [--dry-run] [--report <file.md>] [--preview <out>]
    python manage.py prepare_portraits --regenerate

--preview without a manifest looks at every picture in the folder and touches no database: for each it writes a
before and after picture, and an index.html and report.md with the measurements, the steps, the original's checksum and
the verdict (ready as it is, improved, needs a better original). The preview folder then holds real faces: it stays on
this PC and is deleted after the review.

The manifest is UTF-8 CSV with the columns email, file, visibility (hidden, academy or public) and consent_note.
An address that does not match an employee record exactly is reported and skipped, never guessed. The files in the
folder are only read, never changed. Every import is unapproved until the Administrator approves it in the admin.
"""

import csv
import hashlib
from html import escape
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError

from apps.people import portraits
from apps.people.models import Employee, Portrait


def _img(picture):
    return f'<img src="{escape(picture)}" alt="" height="300">' if picture else ""


class Command(BaseCommand):
    help = "Import employee portraits from a folder with a consent manifest, or regenerate the derivatives"

    def add_arguments(self, parser):
        parser.add_argument("folder", nargs="?")
        parser.add_argument("--manifest")
        parser.add_argument("--dry-run", action="store_true")
        parser.add_argument("--report", help="write the quality inventory as Markdown to this path")
        parser.add_argument("--regenerate", action="store_true", help="make every derivative again from its original")
        parser.add_argument("--preview", help="write a before and after picture of each photograph, an index and a report here")

    def handle(self, *args, folder=None, manifest=None, dry_run=False, report=None, regenerate=False, preview=None,
               **options):
        if regenerate:
            for portrait in Portrait.objects.all():
                portraits.regenerate(portrait)
            self.stdout.write(f"regenerated {Portrait.objects.count()}")
            return
        if not folder or not (manifest or preview):
            raise CommandError("a folder and --manifest or --preview are needed")
        base = Path(folder)
        if not manifest:
            files = sorted(p for p in base.iterdir() if p.is_file() and p.suffix.lower() in portraits.IMAGE_SUFFIXES)
            self._preview([(p.name, p) for p in files], Path(preview))
            return
        previews = []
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
                previews.append((employee.full_name, path))
        for name, file, visibility, size, flags, result in rows:
            self.stdout.write(f"{name} | {file} | {visibility} | {size} | {' '.join(flags) or 'no findings'} | {result}")
            lines.append(f"| {name} | {file} | {visibility} | {size} | {' '.join(flags) or 'no findings'} | {result} |")
        if report:
            Path(report).write_text("# Portrait inventory\n\n" + "\n".join(lines) + "\n", encoding="utf-8")
        if preview:
            self._preview(previews, Path(preview))

    def _preview(self, items, out):
        """Before and after for each (label, path), with the verdict. Reads the files, writes only into out."""
        out.mkdir(parents=True, exist_ok=True)
        counts, rows = {}, []
        for number, (label, path) in enumerate(items, 1):
            raw = path.read_bytes()
            digest = hashlib.sha256(raw).hexdigest()
            try:
                found = portraits.assess(raw)
            except Exception as exc:  # noqa: BLE001 - an unreadable file is reported, never half prepared
                rows.append((label, path.name, "", "not an image", [type(exc).__name__], [], digest))
                counts["not an image"] = counts.get("not an image", 0) + 1
                continue
            derived, steps = portraits.prepare(raw, found)
            verdict, reasons = portraits.verdict(found, steps)
            picture = f"{number:03d}.jpg"
            (out / picture).write_bytes(portraits.before_after(raw, derived["derived"]))
            counts[verdict] = counts.get(verdict, 0) + 1
            rows.append((label, path.name, picture, verdict, reasons,
                         [f'{k} {found[k]}' for k in ("width", "height", "sharpness", "brightness", "contrast", "shown_grain")],
                         digest))
            self.stdout.write(f"{label} | {path.name} | {verdict} | {' '.join(reasons) or 'nothing to say'}")
        summary = " | ".join(f"{verdict} {n}" for verdict, n in sorted(counts.items())) or "no pictures"
        self.stdout.write(f"preview written to {out}: {summary}")
        cells = "".join(
            f"<tr><td>{escape(label)}<br><small>{escape(name)}</small></td>"
            f"<td>{_img(picture)}</td>"
            f"<td><strong>{escape(verdict)}</strong><br>{escape(' '.join(reasons))}</td>"
            f"<td><small>{escape(' | '.join(measured))}<br>{escape(digest[:16])}</small></td></tr>"
            for label, name, picture, verdict, reasons, measured, digest in rows)
        (out / "index.html").write_text(
            "<!doctype html><meta charset=\"utf-8\"><title>Portrait preview</title>"
            "<style>body{font-family:sans-serif;margin:24px}td{vertical-align:top;padding:8px;border-top:1px solid #ccc}</style>"
            f"<h1>Portrait preview</h1><p>{escape(summary)}. Before on the left, after on the right.</p>"
            f"<table>{cells}</table>", encoding="utf-8")
        lines = ["# Portrait preview", "", summary, "", "| who | file | verdict | why | sha256 |", "|---|---|---|---|---|"]
        lines += [f"| {label} | {name} | {verdict} | {' '.join(reasons)} | {digest} |"
                  for label, name, picture, verdict, reasons, measured, digest in rows]
        (out / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
