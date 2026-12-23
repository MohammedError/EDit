#!/usr/bin/env python
"""Publish the Academy's stable entry page on GitHub Pages: https://mohammederror.github.io/EDit/academy/

The Academy runs on the company's own computer behind a Cloudflare quick tunnel whose address changes when the tunnel
restarts. This page never moves: it reads academy/address.json and opens the Academy at the current address.
deploy\\academy\\academy.ps1 watch calls this whenever the address changes.

    python scripts/publish_entry.py https://<a>.trycloudflare.com https://<b>.trycloudflare.com          # dry run
    python scripts/publish_entry.py https://<a>.trycloudflare.com https://<b>.trycloudflare.com --push   # publish

The first address is the main one (the one email links use); the page tries them in order and opens the first whose
health check answers.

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


def render(item, addresses):
    """The page with the addresses filled in. Its script and style are named with a fingerprint of their content, so a
    browser that cached an older version (GitHub Pages allows 10 minutes) fetches the new one."""
    import hashlib

    text = item.read_text(encoding="utf-8")
    for asset in ("entry.js", "entry.css"):
        stamp = hashlib.sha256((SOURCE / asset).read_bytes()).hexdigest()[:10]
        text = text.replace(f'"{asset}"', f'"{asset}?v={stamp}"')
    return text.replace("__ADDRESSES__", " ".join(addresses)).replace("__ADDRESS__", addresses[0])


def build(work, addresses):
    dest = work / TARGET
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir()
    for item in SOURCE.iterdir():
        if item.suffix == ".html":
            (dest / item.name).write_text(render(item, addresses), encoding="utf-8")
        else:
            shutil.copy2(item, dest / item.name)
    stamp = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    payload = {"address": addresses[0], "addresses": addresses, "updated": stamp}
    (dest / "address.json").write_text(json.dumps(payload) + "\n", encoding="utf-8")
    (work / ".nojekyll").touch()


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("addresses", nargs="+", help="the Academy's current public addresses, https://<host>, main first")
    parser.add_argument("--push", action="store_true", help="push to GitHub (without it, nothing leaves this machine)")
    args = parser.parse_args()
    addresses = list(dict.fromkeys(check(a) for a in args.addresses))
    work = worktree()
    try:
        before = git("rev-parse", "HEAD", cwd=work, capture=True)
        previous = work / TARGET / "address.json"
        if previous.is_file() and json.loads(previous.read_text(encoding="utf-8")).get("addresses") == addresses and all(
                (work / TARGET / f.name).is_file() and (work / TARGET / f.name).read_bytes() == (
                    render(f, addresses).encode() if f.suffix == ".html" else f.read_bytes()) for f in SOURCE.iterdir()):
            print("Nothing to publish: the entry page already lists " + " ".join(addresses))
            return
        build(work, addresses)
        git("add", "-A", TARGET, ".nojekyll", cwd=work)
        changes = git("status", "--short", cwd=work, capture=True)
        outside = [line for line in changes.splitlines() if f" {TARGET}/" not in line and not line.endswith(".nojekyll")]
        if outside:
            sys.exit(f"Refusing: the entry page would change files outside {TARGET}/:\n{outside[:5]}")
        git("commit", "--quiet", "-m", "Academy entry page lists " + " ".join(urlparse(a).hostname for a in addresses), cwd=work)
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
