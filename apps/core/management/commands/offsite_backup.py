from django.core.management.base import BaseCommand, CommandError

from apps.core import offsite


class Command(BaseCommand):
    help = "Store an encrypted, verified copy of the newest database backup in the Academy mailbox, or list the copies."

    def add_arguments(self, parser):
        parser.add_argument("--list", action="store_true", help="list the stored copies")
        parser.add_argument("--file", help="copy this dump instead of the newest one")
        parser.add_argument("--fetch", metavar="NAME", help="download and decrypt this copy into --to")
        parser.add_argument("--to", default="/tmp", help="folder for --fetch")

    def handle(self, *args, **options):
        try:
            if options["list"]:
                box = offsite.connect()
                for _, name in offsite.copies(box):
                    self.stdout.write(name)
                box.logout()
                return
            if options["fetch"]:
                from pathlib import Path

                box = offsite.connect()
                number = next((n for n, name in offsite.copies(box) if name == options["fetch"]), None)
                if number is None:
                    raise CommandError(f"no copy named {options['fetch']}")
                _, blob = offsite.fetch(box, number)
                box.logout()
                target = Path(options["to"]) / options["fetch"]
                target.write_bytes(offsite.decrypt(blob, options["fetch"], offsite.key()))
                self.stdout.write(f"restored {target}")
                return
            path = options["file"] or offsite.newest_without_copy()
            if not path:
                self.stdout.write("the newest backup already has a copy")
                return
            self.stdout.write(str(offsite.upload(path)))
        except offsite.OffsiteError as exc:
            raise CommandError(str(exc)) from exc
