"""The owner's visual rule: no signs used as ornament. No dot patterns, no dots, bars, slashes, dashes, stars or hashes as
separators or decoration, on any page, certificate or email. Punctuation inside sentences and working controls are fine."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STYLES = [*sorted((ROOT / "static" / "studio").glob("*.css")), ROOT / "static" / "css" / "academy.css"]


def visible(path):
    """A template's own text: what is left without tags, variables and translated sentences."""
    text = path.read_text(encoding="utf-8")
    text = re.sub(r"<!--.*?-->|\{#.*?#\}|<style.*?</style>|<script.*?</script>|<!DOCTYPE[^>]*>", "", text, flags=re.S)
    text = re.sub(r"\{% blocktranslate.*?%\}.*?\{% endblocktranslate %\}", "x", text, flags=re.S)
    return re.sub(r"\{%.*?%\}|\{\{.*?\}\}|<[^>]*>", "\x00", text, flags=re.S)


def test_templates_use_no_sign_as_a_separator_or_ornament():
    lone = re.compile(r"(?:^|\x00)[\s\u00a0]*[./:;,•·|—–_*#/]+[\s\u00a0]*(?=\x00|$)")
    found = []
    for path in sorted((ROOT / "templates").rglob("*.html")):
        text = visible(path)
        if re.search("[·•]", text) or re.search(r"\s\|\s", text):
            found.append(path.name)
        # a sign alone between two pieces, unless it ends or joins a sentence (".", ":" or "," straight after a word)
        found += [f"{path.name}: {m.group().strip()!r}" for m in lone.finditer(text) if re.search(r"[•·|—–_*#/]", m.group())]
    assert found == []


def test_styles_draw_no_dots_dashes_or_signs():
    for path in STYLES:
        css = re.sub(r"/\*.*?\*/", "", path.read_text(encoding="utf-8"), flags=re.S)
        assert not re.search(r"\b(dotted|dashed|radial-gradient|repeating-\w+-gradient)\b", css), path.name
        assert not re.search(r"list-style(-type)?:\s*(disc|circle|square)", css), path.name
        signs = [m for m in re.findall(r'content:\s*"([^"]*)"', css) if m.strip() and not m.isalnum()]
        assert signs == [], (path.name, signs)


def test_course_copy_has_no_separating_signs():
    from apps.courses.strings import strings
    from apps.mailings.copy import words

    for language in ("ar", "en"):
        for source in (strings(language), words(language)):
            for key, value in source.items():
                for text in value if isinstance(value, list) else [value]:
                    assert not re.search(r"[·•|]|\s[—–]\s", str(text)), key
