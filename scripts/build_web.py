#!/usr/bin/env python
"""Build the static Pause frontend (GitHub Pages) into build/web/<env>/.

    python scripts/build_web.py --env dev              # API fixed at http://127.0.0.1:8000/api/v1
    python scripts/build_web.py --env preview          # API address read at run time from ./api.json

"runtime" builds read the API address from api.json next to index.html each time the page loads, because the
backend sits behind a Cloudflare quick tunnel whose address changes on restart (`academy.cmd tunnel-sync` publishes
it). The CSP then allows only https://*.trycloudflare.com besides the site itself.

The awareness content is read and validated through Django (the same checks as the server), so a build fails on
invalid content. Builds never contain the answer key or the explanations: they come from the API after an answer
is locked. Every path in the output is relative, so the site works under /EDit/ or /EDit/preview/.
"""

import argparse
import hashlib
from html import escape
import json
import os
import sys
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "web"
SRC = WEB / "src"
FONTS = ROOT / "static" / "fonts"
FONTS_USED = (
    "Newsreader-Roman.woff2", "Newsreader-Italic.woff2", "MarkaziText.woff2",
    "IBMPlexSansArabic-Regular.woff2", "IBMPlexSansArabic-SemiBold.woff2", "IBMPlexSansArabic-Bold.woff2",
    "IBMPlexMono-Regular.woff2", "IBMPlexMono-Medium.woff2",
    "OFL-Newsreader.txt", "OFL-MarkaziText.txt", "OFL-IBM-Plex.txt", "OFL-IBM-Plex-Mono.txt",
)
RUNTIME_HOSTS = "https://*.trycloudflare.com"
TITLES = {
    "index": "تمهّل | خمس وقفات · Pause | Five Pauses",
    "verify": "التحقق من شهادة · Verify a certificate | تمهّل Pause",
}
# The organisation that created Pause: the footer credit, and the author and site name when a link is shared.
ORGANISATION = "EVE'S ARTS"
DESCRIPTIONS = {
    "index": "خمس لحظات يومية يراهن عليها المحتالون في تجربة تستغرق نحو أربع دقائق وتنتهي بشهادة يمكن لأي شخص التحقق منها، "
             "من تطوير فريق EVE'S ARTS. Five everyday moments scammers count on, in a four-minute experience that ends "
             "with a certificate anyone can verify. Created by the EVE'S ARTS team.",
    "verify": "تحقّق من شهادة «خمس وقفات» الصادرة من تمهّل، من تطوير فريق EVE'S ARTS. Verify a Five Pauses certificate "
              "issued by Pause, created by the EVE'S ARTS team.",
}
# The mark: two vermilion bars on paper, the brand's only symbol (docs/design/art-direction.md).
ICON = (b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" '
        b'fill="#F3EFE7"/><rect x="9" y="7" width="5" height="18" fill="#C2321A"/>'
        b'<rect x="18" y="7" width="5" height="18" fill="#C2321A"/></svg>')


def setup_django():
    sys.path.insert(0, str(ROOT))
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
    # Build time only: nothing here connects to a database, cache or mail server.
    os.environ.setdefault("DJANGO_SECRET_KEY", "build-only")
    import django

    django.setup()


def load_config(env, api_base):
    path = WEB / "environments" / f"{env}.json"
    if not path.exists():
        sys.exit(f"Unknown environment {env!r} (no {path.relative_to(ROOT)})")
    config = json.loads(path.read_text(encoding="utf-8"))
    if api_base:
        config["api_base"] = api_base.rstrip("/")
    base = config.get("api_base")
    if not base:
        sys.exit(f"{env!r} needs an api_base: 'runtime' or the API's address ending in /api/v1 (--api-base)")
    if base != "runtime":
        parsed = urlparse(base)
        if parsed.scheme not in ("http", "https") or not parsed.netloc:
            sys.exit("--api-base must be an absolute http(s) URL or 'runtime'")
        if env != "dev" and parsed.scheme != "https":
            sys.exit(f"A {env} build needs an https:// API")
    return config


def csp(config):
    if config["api_base"] == "runtime":
        connect = f"'self' {RUNTIME_HOSTS}"
    else:
        parsed = urlparse(config["api_base"])
        connect = f"'self' {parsed.scheme}://{parsed.netloc}"
    return "; ".join([
        "default-src 'none'",
        "script-src 'self'",
        "style-src 'self'",
        "font-src 'self'",
        "img-src 'self' blob: data:",
        f"connect-src {connect}",
        "base-uri 'none'",
        "form-action 'none'",
    ])


def js_module(comment, name, value):
    payload = json.dumps(value, ensure_ascii=False, separators=(",", ":"))
    return f"// {comment}\nexport const {name} = Object.freeze({payload});\n".encode("utf-8")


def assets(env, config):
    from apps.awareness import content

    data = content.load()
    bundle = content.public_bundle(include_answers=False)
    leaked = [q["key"] for q in bundle["questions"]
              if "answer" in q or any("explain" in q[lang] for lang in content.LANGS)]
    if leaked:
        sys.exit(f"Refusing to build: answers would be published for {leaked}")

    public_config = {
        "env": env,
        "api_base": config["api_base"],
        "allow_any_api_host": bool(config.get("allow_any_api_host")),
        "content_version": data["version"],
    }

    files = {
        "app.css": (SRC / "css" / "tokens.css").read_bytes() + b"\n" + (SRC / "css" / "app.css").read_bytes(),
        "js/config.js": js_module("Generated by scripts/build_web.py. Do not edit.", "CONFIG", public_config),
        "js/content.js": js_module("Generated by scripts/build_web.py from content/awareness. Do not edit.",
                                   "CONTENT", bundle),
    }
    for path in sorted((SRC / "js").glob("*.js")):
        files[f"js/{path.name}"] = path.read_bytes()
    for name in FONTS_USED:
        files[f"fonts/{name}"] = (FONTS / name).read_bytes()
    files["icon.svg"] = ICON
    return files


def clear(directory):
    """Empty the directory but keep it (the dev frontend container bind-mounts it)."""
    directory.mkdir(parents=True, exist_ok=True)
    for path in sorted(directory.rglob("*"), key=lambda p: len(p.parts), reverse=True):
        if path.is_dir():
            path.rmdir()
        else:
            path.unlink()


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def build(env, api_base=None, out=None):
    config = load_config(env, api_base)
    setup_django()
    files = assets(env, config)

    digest = hashlib.sha256()
    for name in sorted(files):
        digest.update(name.encode() + b"\0" + files[name] + b"\0")
    version = digest.hexdigest()[:10]

    target = Path(out) if out else ROOT / "build" / "web" / env
    clear(target)
    for name, data in files.items():
        write(target / "assets" / version / name, data)

    template = (WEB / "index.html").read_text(encoding="utf-8")
    policy = csp(config)
    robots = config.get("robots") or "noindex, nofollow"
    for page, prefix, entry in (("index", ".", "app.js"), ("verify", "..", "verify.js")):
        html = (template.replace("__CSP__", policy)
                .replace("__ASSETS__", f"{prefix}/assets/{version}")
                .replace("__HOME__", "./" if page == "index" else "../")
                .replace("__ROBOTS__", robots if page == "index" else "noindex, nofollow")
                .replace("__ENTRY__", entry)
                .replace("__TITLE__", escape(TITLES[page]))
                .replace("__DESCRIPTION__", escape(DESCRIPTIONS[page]))
                .replace("__ORGANISATION__", escape(ORGANISATION)))
        html = html.replace("<!-- Template for both pages (the journey and /verify/). "
                            "scripts/build_web.py fills the __PLACEHOLDERS__. -->\n", "")
        write(target / ("index.html" if page == "index" else "verify/index.html"), html.encode("utf-8"))
    write(target / ".nojekyll", b"")

    size = sum(p.stat().st_size for p in target.rglob("*") if p.is_file())
    print(f"Built {env} -> {target} | assets/{version} | {len(files) + 3} files, {size / 1024:.0f} KiB")
    print(f"API: {config['api_base']}" + (" (read from api.json at run time)" if config["api_base"] == "runtime" else ""))
    return target


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--env", required=True, help="dev, preview or production (web/environments/<env>.json)")
    parser.add_argument("--api-base", help="the API address ending in /api/v1, or runtime")
    parser.add_argument("--out", help="output directory (default build/web/<env>)")
    args = parser.parse_args()
    build(args.env, args.api_base, args.out)


if __name__ == "__main__":
    main()
