"""Build the static GitHub Pages academy data from content/.

    python scripts/build_site.py          # writes site/assets/js/content.js and cert-fonts.js
    python scripts/build_site.py --check  # validate only, exit 1 on problems

The lessons stay in one place (content/), shared with the Django app. Standard library only.
"""

from __future__ import annotations

import base64
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"
SITE = ROOT / "site"
SITE_DEF = CONTENT / "static-site" / "site.json"
LANGS = ("ar", "en")
EXAM_PER_MODULE = 4  # keep in sync with examPerModule in site/assets/js/config.js
LESSON_TEXT_FIELDS = ("title", "objectives", "explanation", "terms", "example", "scenario", "steps", "check", "summary")


class BuildError(Exception):
    pass


def load(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise BuildError(f"{path.relative_to(ROOT)}: {exc}") from exc


def check_choice(where: str, item: dict, answer: int, *, need_explain: bool = True) -> None:
    counts = set()
    for lang in LANGS:
        block = item.get(lang)
        if not isinstance(block, dict):
            raise BuildError(f"{where}: missing '{lang}' block")
        opts = block.get("options")
        if not isinstance(opts, list) or len(opts) < 2:
            raise BuildError(f"{where} [{lang}]: needs at least 2 options")
        if not block.get("prompt") and not block.get("question"):
            raise BuildError(f"{where} [{lang}]: missing prompt")
        if need_explain and not block.get("explain"):
            raise BuildError(f"{where} [{lang}]: missing explain")
        counts.add(len(opts))
    if len(counts) != 1:
        raise BuildError(f"{where}: Arabic and English have different numbers of options")
    if not isinstance(answer, int) or not 0 <= answer < counts.pop():
        raise BuildError(f"{where}: answer index out of range")


def build_lesson(rel: str, module_key: str) -> dict:
    data = load(CONTENT / rel)
    for lang in LANGS:
        block = data.get(lang) or {}
        missing = [f for f in LESSON_TEXT_FIELDS if f not in block]
        if missing:
            raise BuildError(f"{rel} [{lang}]: missing {', '.join(missing)}")
    if data["ar"]["check"]["answer"] != data["en"]["check"]["answer"]:
        raise BuildError(f"{rel}: knowledge-check answer differs between languages")
    check_choice(f"{rel} check", {lang: data[lang]["check"] for lang in LANGS}, data["ar"]["check"]["answer"])
    if not data.get("sources"):
        raise BuildError(f"{rel}: every lesson needs at least one source")
    return {
        "slug": data["slug"],
        "module": module_key,
        "minutes": data.get("minutes", 5),
        "reviewed_on": data.get("reviewed_on", ""),
        "sources": data["sources"],
        "ar": {f: data["ar"][f] for f in LESSON_TEXT_FIELDS},
        "en": {f: data["en"][f] for f in LESSON_TEXT_FIELDS},
    }


def shared_questions(path: Path) -> list[dict]:
    """Take the multiple-choice-compatible questions from the Django quiz (ordering ones are skipped)."""
    out = []
    for q in load(path)["questions"]:
        if q.get("kind") not in ("choice", "true_false", "scenario"):
            continue
        out.append({
            "key": q["key"],
            "module": q["module"],
            "answer": q["ar"]["answer"],
            "ar": {k: q["ar"][k] for k in ("prompt", "options", "explain", "scenario") if k in q["ar"]},
            "en": {k: q["en"][k] for k in ("prompt", "options", "explain", "scenario") if k in q["en"]},
            "_en_answer": q["en"]["answer"],
        })
    return out


def build() -> tuple[dict, list[str]]:
    site = load(SITE_DEF)
    modules, lessons, slugs = [], [], set()
    for m in site["modules"]:
        keys = []
        for rel in m["lessons"]:
            lesson = build_lesson(rel, m["key"])
            if lesson["slug"] in slugs:
                raise BuildError(f"duplicate lesson slug {lesson['slug']}")
            slugs.add(lesson["slug"])
            lessons.append(lesson)
            keys.append(lesson["slug"])
        modules.append({k: m[k] for k in ("key", "icon", "title_ar", "title_en", "summary_ar", "summary_en")} | {"lessons": keys})

    module_keys = {m["key"] for m in modules}
    questions = shared_questions(CONTENT / site["shared_quiz"]) + load(CONTENT / site["extra_questions"])["questions"]
    seen, per_module = set(), {k: 0 for k in module_keys}
    for q in questions:
        where = f"question {q.get('key')}"
        if q["key"] in seen:
            raise BuildError(f"{where}: duplicate key")
        seen.add(q["key"])
        if q["module"] not in module_keys:
            raise BuildError(f"{where}: unknown module {q['module']}")
        if "_en_answer" in q and q.pop("_en_answer") != q["answer"]:
            raise BuildError(f"{where}: answer differs between languages")
        check_choice(where, q, q["answer"])
        per_module[q["module"]] += 1
    short = {k: n for k, n in per_module.items() if n < EXAM_PER_MODULE * 2}
    if short:
        raise BuildError(f"each module needs at least {EXAM_PER_MODULE * 2} exam questions: {short}")

    data = {
        "title_ar": site["title_ar"], "title_en": site["title_en"],
        "summary_ar": site["summary_ar"], "summary_en": site["summary_en"],
        "modules": modules, "lessons": lessons, "questions": questions,
    }
    blob = json.dumps(data, ensure_ascii=False, sort_keys=True)
    data["version"] = hashlib.sha256(blob.encode()).hexdigest()[:12]
    report = [f"{len(modules)} modules, {len(lessons)} lessons, {len(questions)} questions"] + [
        f"  {k}: {n} questions" for k, n in sorted(per_module.items())
    ]
    return data, report


def write_outputs(data: dict) -> None:
    js = SITE / "assets" / "js"
    header = "/* Generated by scripts/build_site.py from content/. Do not edit by hand. */\n"
    (js / "content.js").write_text(
        header + "window.ACADEMY_CONTENT = " + json.dumps(data, ensure_ascii=False, indent=1) + ";\n", encoding="utf-8"
    )
    # Fonts embedded as data URLs so the certificate SVG can be exported to PNG with Arabic shaping intact.
    fonts = {}
    for weight, name in (("400", "Regular"), ("700", "Bold")):
        raw = (SITE / "assets" / "fonts" / f"IBMPlexSansArabic-{name}.woff2").read_bytes()
        fonts[weight] = "data:font/woff2;base64," + base64.b64encode(raw).decode()
    (js / "cert-fonts.js").write_text(header + "window.ACADEMY_CERT_FONTS = " + json.dumps(fonts) + ";\n", encoding="utf-8")


def main(argv: list[str]) -> int:
    try:
        data, report = build()
    except BuildError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    print("\n".join(report))
    if "--check" not in argv:
        write_outputs(data)
        print(f"wrote site/assets/js/content.js (version {data['version']}) and cert-fonts.js")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
