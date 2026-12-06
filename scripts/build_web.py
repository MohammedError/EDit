#!/usr/bin/env python
"""Build the static employee frontend (GitHub Pages) into build/web/<env>/.

    python scripts/build_web.py --env dev
    python scripts/build_web.py --env preview          # demo mode: no server, sample certificate
    python scripts/build_web.py --env production --api-base https://<stable-api-host>/api/v1

The awareness content is read and validated through Django (the same checks as the server), so a build fails on
invalid content. Live builds never contain the answer key or the explanations; demo builds do, because they run
without a server. Every path in the output is relative, so the site works under /EDit/ or /EDit/preview/.
"""

import argparse
import hashlib
from html import escape
import json
import os
import re
import sys
from datetime import date, datetime, time
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "web"
SRC = WEB / "src"
FONTS = ROOT / "static" / "fonts"
SAMPLE_ID = "EA-0000-0000-0000"
SAMPLE_HOLDER = {"ar": "اسم الموظف", "en": "Employee Name"}
TITLES = {"index": "EVE'S ARTS | توعية الموظفين", "verify": "التحقق من شهادة — EVE'S ARTS"}
DESCRIPTIONS = {
    "index": "تجربة توعوية قصيرة لموظفي EVE'S ARTS: خمسة مواقف وخمسة أسئلة وشهادة إتمام. "
             "A short awareness experience for EVE'S ARTS employees: five scenes, five questions, a certificate.",
    "verify": "تحقق من صحة شهادة إتمام صادرة من EVE'S ARTS. Verify a completion certificate issued by EVE'S ARTS.",
}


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
    if config.get("mode") not in ("live", "demo"):
        sys.exit("mode must be 'live' or 'demo'")
    if config["mode"] == "live":
        base = config.get("api_base")
        if not base:
            sys.exit(f"A live build of {env!r} needs --api-base (the API's address, ending in /api/v1)")
        parsed = urlparse(base)
        if parsed.scheme not in ("http", "https") or not parsed.netloc:
            sys.exit("--api-base must be an absolute http(s) URL")
        if env == "production" and parsed.scheme != "https":
            sys.exit("A production build needs an https:// API")
    else:
        config["api_base"] = None
    return config


def csp(config):
    connect = "'self'"
    if config["mode"] == "live":
        parsed = urlparse(config["api_base"])
        connect = f"{parsed.scheme}://{parsed.netloc}"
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


def sample_certificates(config, data):
    from django.test import override_settings
    from django.utils import timezone

    from apps.awareness.certificate_pdf import render, to_png

    completed = timezone.make_aware(datetime.combine(date.fromisoformat(data["reviewed_on"]), time(12)))
    files = {}
    verify_base = config.get("verify_base_url") or "verify/"
    with override_settings(CERTIFICATE_VERIFY_BASE_URL=verify_base):
        for lang in ("ar", "en"):
            pdf = render(holder_name=SAMPLE_HOLDER[lang], public_id=SAMPLE_ID, completed_at=completed,
                         language=lang, title=data["title"][lang], sample=True)
            files[f"certificates/sample-{lang}.pdf"] = pdf
            files[f"certificates/sample-{lang}.png"] = to_png(pdf, width=1400)
    return files


def assets(env, config):
    from apps.awareness import content

    data = content.load()
    demo = config["mode"] == "demo"
    bundle = content.public_bundle(include_answers=demo)
    if not demo:
        leaked = [q["key"] for q in bundle["questions"]
                  if "answer" in q or any("explain" in q[lang] for lang in content.LANGS)]
        if leaked:
            sys.exit(f"Refusing to build: answers would be published for {leaked}")

    public_config = {
        "env": env,
        "mode": config["mode"],
        "api_base": config["api_base"],
        "report_contact": config.get("report_contact") or {
            "ar": content.report_contact("ar"), "en": content.report_contact("en"),
        },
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
    for path in sorted(FONTS.iterdir()):
        if path.suffix in (".woff2", ".txt"):
            files[f"fonts/{path.name}"] = path.read_bytes()
    if demo:
        files.update(sample_certificates(config, data))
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
    if config["mode"] == "demo":
        # Pre-render the demo notice (in the default language) so it holds its space from the first paint; the
        # script swaps in the chosen language. Without it the page jumps down when the notice appears (CLS).
        notice = re.search(r'demoStrip:\s*"([^"]+)"', (SRC / "js" / "strings.js").read_text(encoding="utf-8"))
        template = template.replace('<div id="strip"></div>',
                                    f'<div id="strip"><p class="demo-strip">{escape(notice.group(1))}</p></div>')
    policy = csp(config)
    for page, prefix, entry in (("index", ".", "app.js"), ("verify", "..", "verify.js")):
        html = (template.replace("__CSP__", policy)
                .replace("__ASSETS__", f"{prefix}/assets/{version}")
                .replace("__ENTRY__", entry)
                .replace("__TITLE__", TITLES[page])
                .replace("__DESCRIPTION__", escape(DESCRIPTIONS[page])))
        html = html.replace("<!-- Template for both pages (the journey and /verify/). "
                            "scripts/build_web.py fills the __PLACEHOLDERS__. -->\n", "")
        write(target / ("index.html" if page == "index" else "verify/index.html"), html.encode("utf-8"))
    write(target / ".nojekyll", b"")

    size = sum(p.stat().st_size for p in target.rglob("*") if p.is_file())
    print(f"Built {env} ({config['mode']}) -> {target} | assets/{version} | {len(files) + 3} files, {size / 1024:.0f} KiB")
    if config["mode"] == "live":
        print(f"API: {config['api_base']}")
    return target


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--env", required=True, help="dev, preview or production (web/environments/<env>.json)")
    parser.add_argument("--api-base", help="the API address ending in /api/v1 (required for production)")
    parser.add_argument("--out", help="output directory (default build/web/<env>)")
    args = parser.parse_args()
    build(args.env, args.api_base, args.out)


if __name__ == "__main__":
    main()
