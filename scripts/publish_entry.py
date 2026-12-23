#!/usr/bin/env python
"""Publish the Academy's stable entry page on GitHub Pages: https://mohammederror.github.io/EDit/academy/

The Academy runs on the company's own computer behind a Cloudflare quick tunnel whose address changes when the tunnel
restarts. This page never moves: it reads academy/address.json and opens the Academy at the current address.
deploy\\academy\\academy.ps1 watch calls this whenever the address changes.

    python scripts/publish_entry.py https://<words>.trycloudflare.com          # dry run: shows the change
    python scripts/publish_entry.py https://<words>.trycloudflare.com --push   # publish

Only files under academy/ on the gh-pages branch change, in one commit, pushed as a normal fast-forward. The page holds
no secret: only the public address.
"""

import argparse
import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

sys.path.insert(0, str(Path(__file__).resolve().parent))
from publish_pages import BRANCH, ROOT, git, worktree  # noqa: E402

SOURCE = ROOT / "deploy" / "academy" / "entry"
TARGET = "academy"
ALLOWED_SUFFIXES = (".trycloudflare.com", ".evesarts.com")


def check(address):
    parsed = urlparse(address.rstrip("/"))
    host = parsed.hostname or ""
    if (parsed.scheme != "https" or not host.endswith(ALLOWED_SUFFIXES) or parsed.path or parsed.query
            or parsed.fragment or parsed.username or parsed.port):
        sys.exit(f"Refusing: {address!r} is not https://<name> on {' or '.join(ALLOWED_SUFFIXES)}")
    return f"https://{host}"


def build(work, address):
    dest = work / TARGET
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir()
    for item in SOURCE.iterdir():
        if item.suffix == ".html":
            (dest / item.name).write_text(item.read_text(encoding="utf-8").replace("__ADDRESS__", address), encoding="utf-8")
        else:
            shutil.copy2(item, dest / item.name)
    stamp = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    (dest / "address.json").write_text(json.dumps({"address": address, "updated": stamp}) + "\n", encoding="utf-8")
    (work / ".nojekyll").touch()


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("address", help="the Academy's current public address, https://<host>")
    parser.add_argument("--push", action="store_true", help="push to GitHub (without it, nothing leaves this machine)")
    args = parser.parse_args()
    address = check(args.address)
    work = worktree()
    try:
        before = git("rev-parse", "HEAD", cwd=work, capture=True)
        previous = work / TARGET / "address.json"
        if previous.is_file() and json.loads(previous.read_text(encoding="utf-8")).get("address") == address:
            same = all((work / TARGET / f.name).is_file() for f in SOURCE.iterdir())
            if same and all(
                    (work / TARGET / f.name).read_bytes() == (f.read_text(encoding="utf-8").replace("__ADDRESS__", address).encode()
                                                          if f.suffix == ".html" else f.read_bytes()) for f in SOURCE.iterdir()):
                print(f"Nothing to publish: the entry page already opens {address}")
                return
        build(work, address)
        git("add", "-A", TARGET, ".nojekyll", cwd=work)
        changes = git("status", "--short", cwd=work, capture=True)
        outside = [line for line in changes.splitlines() if f" {TARGET}/" not in line and not line.endswith(".nojekyll")]
        if outside:
            sys.exit(f"Refusing: the entry page would change files outside {TARGET}/:\n{outside[:5]}")
        git("commit", "--quiet", "-m", f"Academy entry page opens {urlparse(address).hostname}", cwd=work)
        after = git("rev-parse", "HEAD", cwd=work, capture=True)
        if args.push:
            git("push", "--quiet", "origin", f"HEAD:{BRANCH}", cwd=work)
            print(f"Pushed {after[:7]} to {BRANCH} (was {before[:7]}). GitHub Pages updates within a minute or two.")
        else:
            print(f"Dry run: committed {after[:7]} locally in a temporary worktree only; nothing was pushed.")
    finally:
        git("worktree", "remove", "--force", str(work))


if __name__ == "__main__":
    main()
