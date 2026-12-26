"""Every static file a page or a script asks for exists in the production manifest.

Production serves static files through CompressedManifestStaticFilesStorage, where a template that names a file that is
gone fails only when that page renders with DEBUG off, and a script module that imports a file that is gone fails only
in the browser. Run after `collectstatic` with production settings:

    python manage.py collectstatic --noinput && python scripts/check_static_references.py
"""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "staticfiles" / "staticfiles.json"
TEMPLATE_STATIC = re.compile(r"""\{%\s*static\s+['"]([^'"]+)['"]\s*%\}""")
LITERAL_STATIC = re.compile(r"""["'(]/static/([^"')?#]+)""")
JS_IMPORT = re.compile(r"""(?:import\s[^'"]*|import\(|from\s)\s*['"](\./[^'"]+)['"]""")


def main():
    if not MANIFEST.exists():
        raise SystemExit("staticfiles/staticfiles.json is missing: run collectstatic with production settings first")
    known = set(json.loads(MANIFEST.read_text(encoding="utf-8"))["paths"])
    missing = []
    for template in sorted((ROOT / "templates").rglob("*.html")):
        text = template.read_text(encoding="utf-8")
        for name in TEMPLATE_STATIC.findall(text) + LITERAL_STATIC.findall(text):
            if "{" in name:  # built from a variable (for example a cover by name): checked by the cover tests
                continue
            if name not in known:
                missing.append(f"{template.relative_to(ROOT)}: {name}")
    for script in sorted((ROOT / "static").rglob("*.js")):
        if "vendor" in script.parts:
            continue
        for path in JS_IMPORT.findall(script.read_text(encoding="utf-8")):
            target = (script.parent / path).resolve()
            name = target.relative_to((ROOT / "static").resolve()).as_posix()
            if name not in known:
                missing.append(f"{script.relative_to(ROOT)} imports {path}")
    if missing:
        print("Static files asked for but not in the manifest:")
        print("\n".join(f"  {m}" for m in missing))
        sys.exit(1)
    print(f"every static reference found in the manifest ({len(known)} files)")


if __name__ == "__main__":
    main()
