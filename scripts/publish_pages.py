#!/usr/bin/env python
"""Publish a static build to GitHub Pages (the gh-pages branch), or roll a publish back.

    python scripts/publish_pages.py --source build/web/preview --target preview            # dry run: shows the change
    python scripts/publish_pages.py --source build/web/preview --target preview --push     # /EDit/preview/
    python scripts/publish_pages.py --source build/web/production --target root --push     # /EDit/ (go-live)
    python scripts/publish_pages.py --api-json https://<words>.trycloudflare.com/api/v1 --target preview --push
    python scripts/publish_pages.py --rollback <commit> --push                              # undo one publish

`root` replaces everything at the site root except preview/, api.json and .nojekyll, and refuses builds whose API is
neither "runtime" nor https. `--api-json` changes only <target>/api.json: where "runtime" builds find the API (the
Cloudflare quick tunnel's address changes when it restarts; `academy.cmd tunnel-sync -Public` calls this). Every publish is one commit on gh-pages, so a rollback is a `git revert` of that commit (a normal
fast-forward push: no history is rewritten). The tag `pages-live-before-redesign` marks the site as it was before
the redesign went live.
"""

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
BRANCH = "gh-pages"
KEEP_AT_ROOT = {".git", "preview", ".nojekyll", "api.json"}
API_JSON_HOST_SUFFIX = ".trycloudflare.com"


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
    mode = re.search(r'"mode":"(\w+)"', text)  # builds before the redesign had a demo mode
    api = re.search(r'"api_base":(null|"[^"]*")', text)
    return (mode.group(1) if mode else "live"), (api.group(1).strip('"') if api and api.group(1) != "null" else None)


def check_source(source, target):
    if not (source / "index.html").is_file() or not (source / "verify" / "index.html").is_file():
        sys.exit(f"{source} has no index.html and verify/index.html: build it first with scripts/build_web.py")
    mode, api = build_config(source)
    if target == "root":
        if mode != "live":
            sys.exit("Refusing to publish a demo build at the site root (use --target preview)")
        if api != "runtime" and (not api or not api.startswith("https://")):
            sys.exit(f"Refusing to publish at the root: the build's API is not https ({api})")
        host = urlparse(api).hostname or ""
        if host == "localhost" or host.startswith("127.") or host.endswith((".localhost", ".test", ".local")):
            sys.exit(f"Refusing to publish at the root: the build's API is a local address ({api})")
    print(f"Source: {source} (mode {mode}, API {api or 'none: runs in the browser'})")


def check_api_url(url):
    """The address must be the API of a quick tunnel: https://<name>.trycloudflare.com/api/v1, nothing else."""
    parsed = urlparse(url)
    host = parsed.hostname or ""
    if (parsed.scheme != "https" or not host.endswith(API_JSON_HOST_SUFFIX) or parsed.path.rstrip("/") != "/api/v1"
            or parsed.query or parsed.fragment or parsed.username or parsed.port):
        sys.exit(f"Refusing: {url!r} is not https://<name>{API_JSON_HOST_SUFFIX}/api/v1")
    return f"https://{host}/api/v1"


def worktree():
    git("fetch", "--quiet", "origin", BRANCH)
    path = Path(tempfile.mkdtemp(prefix="pages-"))
    git("worktree", "add", "--quiet", "--detach", str(path), f"origin/{BRANCH}")
    return path


def write_api_json(work, target, url):
    dest = (work / "preview") if target == "preview" else work
    dest.mkdir(exist_ok=True)
    payload = {"api_base": url, "updated": datetime.now(timezone.utc).replace(microsecond=0).isoformat()}
    (dest / "api.json").write_text(json.dumps(payload) + "\n", encoding="utf-8")


def replace_contents(work, source, target):
    if target == "preview":
        dest = work / "preview"
        api_json = (dest / "api.json").read_bytes() if (dest / "api.json").is_file() else None
        if dest.exists():
            shutil.rmtree(dest)
        shutil.copytree(source, dest, ignore=shutil.ignore_patterns(".nojekyll"))
        if api_json is not None:  # the tunnel address is published separately; a site update keeps it
            (dest / "api.json").write_bytes(api_json)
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
    parser.add_argument("--api-json", metavar="URL", help="only write <target>/api.json pointing at this API address")
    parser.add_argument("--push", action="store_true", help="push to GitHub (without it, nothing leaves this machine)")
    parser.add_argument("--message", help="commit message")
    args = parser.parse_args()
    if sum(bool(x) for x in (args.rollback, args.source, args.api_json)) != 1:
        parser.error("use one of --source, --api-json (each with --target), or --rollback")
    if (args.source or args.api_json) and not args.target:
        parser.error("--source and --api-json need --target")

    if args.api_json:
        args.api_json = check_api_url(args.api_json)
    if args.source:
        args.source = args.source.resolve()
        check_source(args.source, args.target)
    work = worktree()
    try:
        before = git("rev-parse", "HEAD", cwd=work, capture=True)
        if args.rollback:
            git("revert", "--no-edit", args.rollback, cwd=work)
        else:
            if args.api_json:
                write_api_json(work, args.target, args.api_json)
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
            if args.api_json:
                outside = [line for line in changes.splitlines() if not line.endswith("api.json")]
                if outside:
                    sys.exit(f"Refusing: an api.json update would change other files:\n{outside[:5]}")
            message = args.message or (
                f"Point {args.target}/api.json at the current API tunnel" if args.api_json
                else "Publish Pause at the site root (go-live)" if args.target == "root"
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
