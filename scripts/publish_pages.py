#!/usr/bin/env python
"""Publish a static build to GitHub Pages (the gh-pages branch), or roll a publish back.

    python scripts/publish_pages.py --source build/web/preview --target preview            # dry run: shows the change
    python scripts/publish_pages.py --source build/web/preview --target preview --push     # /EDit/preview/
    python scripts/publish_pages.py --source build/web/production --target root --push     # /EDit/ (go-live)
    python scripts/publish_pages.py --rollback <commit> --push                              # undo one publish

`root` replaces everything at the site root except preview/ and .nojekyll, and refuses demo builds and builds whose
API is not https. Every publish is one commit on gh-pages, so a rollback is a `git revert` of that commit (a normal
fast-forward push: no history is rewritten). The tag `pages-live-before-redesign` marks the site as it was before
the redesign went live.
"""

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
BRANCH = "gh-pages"
KEEP_AT_ROOT = {".git", "preview", ".nojekyll"}


def git(*args, cwd=ROOT, capture=False):
    # Builds are LF; store them byte for byte (no CRLF conversion on Windows checkouts).
    result = subprocess.run(["git", "-c", "core.autocrlf=false", *args], cwd=cwd, text=True, capture_output=capture,
                            check=True)
    return result.stdout.strip() if capture else None


def build_config(source):
    configs = list(source.glob("assets/*/js/config.js"))
    if len(configs) != 1:
        sys.exit(f"{source} does not look like a build from scripts/build_web.py (no single assets/*/js/config.js)")
    text = configs[0].read_text(encoding="utf-8")
    mode = re.search(r'"mode":"(\w+)"', text)
    api = re.search(r'"api_base":(null|"[^"]*")', text)
    return (mode.group(1) if mode else None), (api.group(1).strip('"') if api and api.group(1) != "null" else None)


def check_source(source, target):
    if not (source / "index.html").is_file() or not (source / "verify" / "index.html").is_file():
        sys.exit(f"{source} has no index.html and verify/index.html: build it first with scripts/build_web.py")
    mode, api = build_config(source)
    if target == "root":
        if mode != "live":
            sys.exit("Refusing to publish a demo build at the site root (use --target preview)")
        if not api or not api.startswith("https://"):
            sys.exit(f"Refusing to publish at the root: the build's API is not https ({api})")
        host = urlparse(api).hostname or ""
        if host == "localhost" or host.startswith("127.") or host.endswith((".localhost", ".test", ".local")):
            sys.exit(f"Refusing to publish at the root: the build's API is a local address ({api})")
    print(f"Source: {source} (mode {mode}, API {api or 'none: runs in the browser'})")


def worktree():
    git("fetch", "--quiet", "origin", BRANCH)
    path = Path(tempfile.mkdtemp(prefix="pages-"))
    git("worktree", "add", "--quiet", "--detach", str(path), f"origin/{BRANCH}")
    return path


def replace_contents(work, source, target):
    if target == "preview":
        dest = work / "preview"
        if dest.exists():
            shutil.rmtree(dest)
        shutil.copytree(source, dest, ignore=shutil.ignore_patterns(".nojekyll"))
    else:
        for entry in work.iterdir():
            if entry.name in KEEP_AT_ROOT:
                continue
            shutil.rmtree(entry) if entry.is_dir() else entry.unlink()
        for entry in source.iterdir():
            if entry.name in KEEP_AT_ROOT:
                continue
            (shutil.copytree if entry.is_dir() else shutil.copy2)(entry, work / entry.name)
    (work / ".nojekyll").touch()


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--source", type=Path, help="a build directory from scripts/build_web.py")
    parser.add_argument("--target", choices=["preview", "root"], help="preview = /EDit/preview/, root = /EDit/")
    parser.add_argument("--rollback", metavar="COMMIT", help="revert this gh-pages commit instead of publishing")
    parser.add_argument("--push", action="store_true", help="push to GitHub (without it, nothing leaves this machine)")
    parser.add_argument("--message", help="commit message")
    args = parser.parse_args()
    if bool(args.rollback) == bool(args.source or args.target):
        parser.error("use either --source with --target, or --rollback")
    if args.source and not args.target:
        parser.error("--source needs --target")

    if args.source:
        args.source = args.source.resolve()
        check_source(args.source, args.target)
    work = worktree()
    try:
        before = git("rev-parse", "HEAD", cwd=work, capture=True)
        if args.rollback:
            git("revert", "--no-edit", args.rollback, cwd=work)
        else:
            replace_contents(work, args.source, args.target)
            git("add", "-A", ".", cwd=work)
            changes = git("status", "--short", cwd=work, capture=True)
            if not changes:
                print("Nothing to publish: the branch already has this build.")
                return
            outside = [line for line in changes.splitlines() if args.target == "preview" and " preview/" not in line]
            if outside:
                sys.exit(f"Refusing: a preview publish would change files outside preview/:\n{outside[:5]}")
            print(f"{len(changes.splitlines())} file(s) change under {'preview/' if args.target == 'preview' else 'the root'}")
            message = args.message or (
                "Publish the employee awareness experience at the site root (go-live)" if args.target == "root"
                else "Update the preview at /preview/")
            git("commit", "--quiet", "-m", message, cwd=work)
        after = git("rev-parse", "HEAD", cwd=work, capture=True)
        if args.push:
            git("push", "--quiet", "origin", f"HEAD:{BRANCH}", cwd=work)
            print(f"Pushed {after[:7]} to {BRANCH} (was {before[:7]}). GitHub Pages updates within a minute or two.")
            print(f"To undo: python scripts/publish_pages.py --rollback {after[:7]} --push")
        else:
            print(f"Dry run: committed {after[:7]} locally in a temporary worktree only; nothing was pushed.")
    finally:
        git("worktree", "remove", "--force", str(work))


if __name__ == "__main__":
    main()
