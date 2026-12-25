"""One course, several languages.

The structure is shared by every language: modules, lessons, which activities there are, which option is right, how
many points and attempts, what is required. Only the words differ. The first language's words live where they always
did (Course.title, Lesson.title, Block.data); every other language's words live in `texts[language]` beside them, in
the same shape, so a language is a lens:

- `view(kind, data, words)`: the element as a reader of that language sees it (structure from `data`, words from them).
- `words_of(kind, data)`: just the words of an element, to keep for its language.
- `restructure(kind, new, old)`: an edit made while looking through another language changes the shared structure
  (an option added, a right answer moved) but must not overwrite the first language's words.

Nothing here writes training content: an empty word stays empty and is reported as missing, never filled in.
"""

import copy
import re
from html import unescape

# For each kind: the plain fields that hold words, and the lists whose rows hold words (by row key).
WORDS = {
    "text": (("html",), {}),
    "notice": (("html",), {}),
    "image": (("alt", "caption"), {}),
    "file": (("label",), {}),
    "steps": ((), {"items": ("text",)}),
    "details": ((), {"items": ("title", "html")}),
    "scenario": ((), {"scenes": ("text",), "choices": ("text", "feedback")}),  # links and endings are shared structure
    "divider": ((), {}),
    "question": (("situation", "prompt", "explanation", "cue"), {"options": ("text", "feedback")}),
    "checklist": (("prompt",), {"items": ("text",)}),
    "acknowledgment": (("statement",), {}),
    "sources": ((), {"items": ("title", "publisher", "date", "note")}),  # the link is the same in every language
}
COURSE_WORDS = ("title", "summary", "goal", "audience")


def _said(value):
    """Whether a field says anything (rich text with only empty tags says nothing)."""
    return bool(unescape(re.sub(r"<[^>]+>", "", value or "")).strip())


def words_of(kind, data):
    fields, lists = WORDS[kind]
    found = {name: data.get(name, "") for name in fields}
    for name, columns in lists.items():
        found[name] = {row["key"]: {c: row.get(c, "") for c in columns} for row in data.get(name, [])}
    return found


def view(kind, data, words):
    """`data` with its words replaced by `words` (missing ones empty). `words` None means the first language."""
    if words is None:
        return data
    fields, lists = WORDS[kind]
    seen = copy.deepcopy(data)
    for name in fields:
        seen[name] = words.get(name, "") or ""
    for name, columns in lists.items():
        rows = words.get(name) or {}
        for row in seen.get(name, []):
            mine = rows.get(row["key"]) or {}
            for c in columns:
                row[c] = mine.get(c, "") or ""
    return seen


def restructure(kind, new, old):
    """The shared data after an edit made in another language: structure from `new`, first-language words from `old`
    (empty for rows that did not exist before)."""
    return view(kind, new, words_of(kind, old))


def plain_words(kind, data):
    """Every word of an element as plain lines, in reading order: what a translator reads beside the field they fill."""
    found = words_of(kind, data)
    fields, lists = WORDS[kind]
    lines = []
    clean = lambda v: re.sub(r"[ \t]+", " ", unescape(re.sub(r"<(?:br|/p|/li|/h\d)[^>]*>", "\n", v or "")).replace("\xa0", " "))  # noqa: E731
    take = lambda v: [x.strip() for x in re.sub(r"<[^>]+>", "", clean(v)).split("\n") if x.strip()]  # noqa: E731
    for name in (f for f in fields if f != "explanation"):
        lines += take(found[name])
    for name, columns in lists.items():
        for row in found[name].values():
            for c in columns:
                lines += take(row[c])
    if "explanation" in fields:  # shown after the options, as in the editor
        lines += take(found["explanation"])
    return "\n".join(lines)


def gaps(kind, data, words):
    """How many words the first language has here, and how many of them this language still lacks."""
    first, other = words_of(kind, data), words or {}
    fields, lists = WORDS[kind]
    needed = missing = 0
    for name in fields:
        if _said(first[name]):
            needed += 1
            missing += not _said(other.get(name))
    for name, columns in lists.items():
        theirs = other.get(name) or {}
        for key, row in first[name].items():
            for c in columns:
                if _said(row[c]):
                    needed += 1
                    missing += not _said((theirs.get(key) or {}).get(c))
    return needed, missing


# ---- A whole course -------------------------------------------------------------------------------------------

def coverage(course, draft):
    """For each language the course is offered in: how complete it is and where words are missing.
    {"ar": {"percent": 100, "missing": 0, "needed": n, "places": [...]}, "en": {...}}"""
    found = {}
    for code in course.offered:
        if code == course.language:
            found[code] = {"percent": 100, "needed": 0, "missing": 0, "places": []}
            continue
        needed = missing = 0
        places = []

        def count(n, m, at, item=None, lesson=None):
            nonlocal needed, missing
            needed += n
            missing += m
            if m:
                places.append({"at": at, "id": str(item.pk) if item else None, "lesson": str(lesson.pk) if lesson else None})

        theirs = (course.texts or {}).get(code, {})
        n = sum(1 for f in COURSE_WORDS if _said(getattr(course, f)))
        count(n, sum(1 for f in COURSE_WORDS if _said(getattr(course, f)) and not _said(theirs.get(f))), "course")
        for module, lessons in draft:
            if module.title.strip():
                count(1, not _said((module.texts or {}).get(code, {}).get("title")), "module", module)
            for lesson, rows in lessons:
                if lesson.title.strip():
                    count(1, not _said((lesson.texts or {}).get(code, {}).get("title")), "lesson", lesson, lesson)
                for block in rows:
                    n, m = gaps(block.kind, block.data, (block.texts or {}).get(code))
                    count(n, m, "block", block, lesson)
        found[code] = {"percent": 100 if not needed else (needed - missing) * 100 // needed,
                       "needed": needed, "missing": missing, "places": places}
    return found


def snapshot_in(snap, code, force=False):
    """A published snapshot as a reader of `code` sees it, in the same shape, so every learner page works unchanged.
    The first language, a language not ready (unless `force`, for the author's preview), and snapshots from before
    languages existed come back as they are."""
    course = snap["course"]
    if code == course["language"] or code not in (snap.get("languages", []) if force else snap.get("ready", [])):
        return snap
    seen = copy.deepcopy(snap)
    words = course.get("texts", {}).get(code, {})
    for field in COURSE_WORDS:
        seen["course"][field] = words.get(field, "") or ""
    seen["course"]["language"] = code
    for module in seen["modules"]:
        module["title"] = (module.get("texts") or {}).get(code, {}).get("title", "") or ""
        for lesson in module["lessons"]:
            lesson["title"] = (lesson.get("texts") or {}).get(code, {}).get("title", "") or ""
            for block in lesson["blocks"]:
                block["data"] = view(block["kind"], block["data"], (block.get("texts") or {}).get(code, {}))
    return seen


def ready_in(snap):
    return snap.get("ready") or [snap["course"]["language"]]


def reading_language(snap, wanted, fallback=True):
    """The language someone reads a version in: theirs when it is ready, else the course's first (when allowed)."""
    ready = ready_in(snap)
    if wanted in ready:
        return wanted
    return snap["course"]["language"] if fallback else None
