"""Import and prepare employee portraits from a folder the Administrator provides (apps/people/portraits.py).

    python manage.py prepare_portraits <folder> --preview <out folder>
    python manage.py prepare_portraits <folder> --draft-manifest <manifest.csv> [--mapping <email and file.csv>]
    python manage.py prepare_portraits <folder> --manifest <file.csv> [--dry-run] [--report <file.md>] [--preview <out>]
    python manage.py prepare_portraits --regenerate

--preview without a manifest looks at every picture in the folder and touches no database: for each it writes a
before and after picture, and an index.html and report.md with the measurements, the steps, the original's checksum and
the verdict (ready as it is, improved, needs a better original). The preview folder then holds real faces: it stays on
this PC and is deleted after the review.

--draft-manifest writes the consent manifest's first draft: one row per photograph whose address matches an employee
record exactly, every row `hidden` with an empty consent note, for the owner to complete from each employee's consent.
The address comes from the file's name (`name@example.com.jpg`) or from --mapping: a CSV with an address column (email)
and a file column (file, avatar, image, photo or picture), or JSON records with the same fields, as a list or under
"rows" (the shape of Snipe-IT's user list). A path or a link counts by its last part. It reports every
photograph that matches nobody and every current employee without a photograph. Nothing is guessed or stored.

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


EMAIL_KEYS = ("email", "e-mail", "email address")
FILE_KEYS = ("file", "avatar", "image", "photo", "picture")


def _mapping_rows(path):
    """(address, file value) pairs from a mapping: a CSV with an address column and a file column, or JSON, either a list
    of records or an object whose "rows" holds them (the shape of Snipe-IT's user list), each record with an address
    field and a file field. Keys are matched without regard to case; nothing else in a record is read."""
    path = Path(path)
    if path.suffix.lower() == ".json":
        import json

        data = json.loads(path.read_text(encoding="utf-8-sig"))
        records = data.get("rows", []) if isinstance(data, dict) else data
        if not isinstance(records, list):
            raise CommandError("a JSON mapping is a list of records or an object with rows")
    else:
        with open(path, encoding="utf-8-sig", newline="") as handle:
            records = list(csv.DictReader(handle))
    pairs = []
    for record in records:
        if not isinstance(record, dict):
            continue
        keys = {str(k).strip().lower(): k for k in record}
        email_key = next((keys[k] for k in EMAIL_KEYS if k in keys), None)
        file_key = next((keys[k] for k in FILE_KEYS if k in keys), None)
        if email_key is None or file_key is None:
            raise CommandError("the mapping needs an address field (email) and a file field (file, avatar, image, photo or picture)")
        pairs.append((str(record[email_key] or "").strip().lower(), str(record[file_key] or "").strip()))
    return pairs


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
        parser.add_argument("--draft-manifest", help="write a first manifest, every row hidden, from addresses in file names or --mapping")
        parser.add_argument("--mapping", help="a CSV with an address column and a file column, for --draft-manifest")

    def handle(self, *args, folder=None, manifest=None, dry_run=False, report=None, regenerate=False, preview=None,
               draft_manifest=None, mapping=None, **options):
        if regenerate:
            for portrait in Portrait.objects.all():
                portraits.regenerate(portrait)
            self.stdout.write(f"regenerated {Portrait.objects.count()}")
            return
        if not folder or not (manifest or preview or draft_manifest):
            raise CommandError("a folder and --manifest, --preview or --draft-manifest are needed")
        base = Path(folder)
        if draft_manifest:
            self._draft(base, Path(draft_manifest), Path(mapping) if mapping else None)
            return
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

    def _draft(self, base, out, mapping):
        """The manifest's first draft. Exact addresses only; every row hidden until the owner records consent."""
        files = {p.name.lower(): p.name for p in base.iterdir() if p.is_file() and p.suffix.lower() in portraits.IMAGE_SUFFIXES}
        pairs, unnamed = [], []
        if mapping:
            for email, value in _mapping_rows(mapping):
                name = value.replace("\\", "/").rstrip("/").split("/")[-1].split("?")[0]
                if email and name:
                    pairs.append((email, files.get(name.lower(), name)))
        else:
            for key, name in sorted(files.items()):
                stem = name.rsplit(".", 1)[0].strip().lower()
                if "@" in stem and "." in stem.split("@")[-1]:
                    pairs.append((stem, name))
                else:
                    unnamed.append(name)
        rows, unmatched, missing_files = [], [], []
        for email, name in pairs:
            employee = Employee.objects.filter(email__iexact=email).first()
            if name.lower() not in files:
                missing_files.append(f"{email} {name}")
            elif employee is None:
                unmatched.append(f"{email} {name}")
            else:
                rows.append((employee.email, name))
        found = {email.lower() for email, _ in rows}
        without = [e.email for e in Employee.objects.filter(employment_status=Employee.EmploymentStatus.ACTIVE)
                   .exclude(account_status=Employee.AccountStatus.DISABLED).order_by("email") if e.email.lower() not in found]
        with open(out, "w", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(["email", "file", "visibility", "consent_note"])
            for email, name in rows:
                writer.writerow([email, name, Portrait.Visibility.HIDDEN, ""])
        self.stdout.write(f"draft manifest written to {out}: {len(rows)} photographs matched, every row hidden until consent is recorded")
        for label, items in (("matches no employee record", unmatched), ("file not in the folder", missing_files),
                             ("not named by an address", unnamed), ("current employee without a photograph", without)):
            for item in items:
                self.stdout.write(f"{label}: {item}")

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
