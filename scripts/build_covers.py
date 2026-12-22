"""Writes static/studio/covers/*.svg from apps/courses/covers.py. Run after changing a cover; a test keeps them in step."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from apps.courses import covers  # noqa: E402

FOLDER = ROOT / "static" / "studio" / "covers"



def stylesheet():
    """Colours that let text stand on an artwork's own sheet: .art--<name> sets --sheet, --on, --on-soft and --act."""
    from scripts.build_design_rationale import contrast

    out = ["/* Written by scripts/build_covers.py from apps/courses/covers.py. */"]
    for name, (sheet, _, dark, _) in covers.ARTS.items():
        on, act = ("#ffffff", "#ffffff") if dark else ("#10263d", "#0d4170")
        soft = next(c for c in (("#c5d8e8", "#f3d9db", "#fbeaeb", "#ffffff") if dark else ("#4a5d72", "#33475c", "#10263d")) if contrast(c, sheet) >= 4.5)
        label = next(c for c in ((sheet, "#0d4170") if dark else ("#ffffff",)) if contrast(c, act) >= 4.5)
        assert contrast(on, sheet) >= 4.5 and contrast(act, sheet) >= 3, name
        out.append(f".art--{name} {{ --sheet: {sheet}; --on: {on}; --on-soft: {soft}; --act: {act}; --act-label: {label}; }}")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    FOLDER.mkdir(parents=True, exist_ok=True)
    for name in covers.NAMES:
        (FOLDER / f"{name}.svg").write_text(covers.svg(name, live=True), encoding="utf-8", newline="\n")
    (ROOT / "static" / "studio" / "arts.css").write_text(stylesheet(), encoding="utf-8", newline="\n")
    print(len(covers.NAMES), "covers")
