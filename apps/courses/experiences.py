"""Designed experiences over a lesson's own content (docs/academy/experience/system.md).

An experience never changes what a lesson says, asks or records. It is a list of parts, each of a registered type, that
show the lesson's own blocks through a designed interaction. Authors build the draft in the Creation Center; whoever
may publish courses publishes it. On the learner's page each part is checked against the lesson as published: a part
that no longer fits (a later version changed the lesson) is left out on its own, so nothing broken is ever shown.

Part types and their data:
- decisions: {"blocks": [<question key>, ...]} two or more of the lesson's questions, in lesson order, shown as one path
  of decisions: where the learner is, what each decision came to, the next decision, and a closing summary.
- explorer: {"block": <details key>} the lesson's unfolding details, explored one at a time with what was explored.
- channel: {"block": <question key>, "real": {code: words}, "routes": {<option key>: "known" | "same" | "act"}} the channel
  map in a situation: the message arrives through its channel; the option chosen is drawn as its route.
- compare: {"blocks": [<notice key>, <notice key>], "real": {...}} both ways of checking explored on the map.
- rule: {"block": <notice key>, "real": {...}} a notice that settles the map.
"real" names the real party in the lesson's own words, in every language the course is offered in.
"""

import re

ROUTES = ("known", "same", "act")
TYPES = ("decisions", "explorer", "channel", "compare", "rule")
CHANNEL_TYPES = ("channel", "compare", "rule")
MAX_PARTS = 12
VISIBLE_SIGNS = re.compile(r"[.,;:!?،؛؟'\"()\[\]{}\-_/\\|*#@&%+=<>~`^$]")


def parts_of(config):
    """The parts of a stored configuration (the first experience was written as "scenes")."""
    if not isinstance(config, dict):
        return []
    parts = config.get("parts", config.get("scenes"))
    if not isinstance(parts, list):
        return []
    named = {"message": "channel"}
    return [{**p, "type": named.get(p.get("type"), p.get("type"))} for p in parts if isinstance(p, dict)][:MAX_PARTS]


def _real_problems(part, languages):
    real = part.get("real") if isinstance(part.get("real"), dict) else {}
    found = []
    if not all(isinstance(real.get(code), str) and real[code].strip() for code in languages):
        found.append("real_missing")
    elif any(VISIBLE_SIGNS.search(real[code]) for code in languages):
        found.append("real_signs")  # the owner's rule: no punctuation or symbols in what employees see
    return found


def part_problems(part, blocks, languages=("ar", "en")):
    """Codes for whatever keeps one part from fitting a lesson whose blocks (by key) are given. Empty: it fits."""
    kind = part.get("type")
    if kind == "decisions":
        keys = part.get("blocks")
        if not isinstance(keys, list) or len(keys) < 2 or len(set(keys)) != len(keys) \
                or any((blocks.get(k) or {}).get("kind") != "question" for k in keys):
            return ["decisions_blocks"]
        return []
    if kind == "explorer":
        block = blocks.get(part.get("block")) or {}
        if block.get("kind") != "details" or len(block.get("data", {}).get("items", [])) < 2:
            return ["explorer_block"]
        return []
    if kind == "channel":
        block = blocks.get(part.get("block")) or {}
        if block.get("kind") != "question" or not block["data"].get("situation"):
            return ["channel_block"]
        routes = part.get("routes") if isinstance(part.get("routes"), dict) else {}
        found = []
        if set(routes) != {o["key"] for o in block["data"]["options"]} or any(r not in ROUTES for r in routes.values()):
            found.append("channel_routes")
        return found + _real_problems(part, languages)
    if kind == "compare":
        keys = part.get("blocks")
        if not isinstance(keys, list) or len(keys) != 2 or keys[0] == keys[1] \
                or any((blocks.get(k) or {}).get("kind") != "notice" for k in keys):
            return ["compare_blocks"]
        return _real_problems(part, languages)
    if kind == "rule":
        if (blocks.get(part.get("block")) or {}).get("kind") != "notice":
            return ["rule_block"]
        return _real_problems(part, languages)
    return ["part_type"]


def problems(parts, lesson, languages=("ar", "en")):
    """Codes for the whole experience against one lesson, each part's codes tagged with its place."""
    blocks = {b["id"]: b for b in lesson.get("blocks", [])}
    found = []
    if len(parts) > MAX_PARTS:
        found.append({"part": None, "code": "too_many"})
    for at, part in enumerate(parts):
        found.extend({"part": at, "code": code} for code in part_problems(part, blocks, languages))
    if sum(1 for p in parts if p.get("type") == "decisions") > 1:
        found.append({"part": None, "code": "decisions_twice"})
    return found


def offered(lesson):
    """The part types this lesson's blocks can carry, for the Creation Center's menu."""
    kinds = [b["kind"] for b in lesson.get("blocks", [])]
    situations = sum(1 for b in lesson.get("blocks", []) if b["kind"] == "question" and b["data"].get("situation"))
    found = []
    if kinds.count("question") >= 2:
        found.append("decisions")
    if any(b["kind"] == "details" and len(b["data"].get("items", [])) >= 2 for b in lesson.get("blocks", [])):
        found.append("explorer")
    if situations:
        found.append("channel")
    if kinds.count("notice") >= 2:
        found.append("compare")
    if kinds.count("notice") and situations:
        found.append("rule")
    return found


WORDS = ("map", "you", "channel_message", "channel_known", "faker", "arrives", "compare_hint", "path", "case", "next",
         "summary", "right", "wrong", "open", "explore_hint", "explored")


def for_lesson(lesson, code, t, draft=False):
    """The experience of this lesson as the page needs it, in the language it is read in, or None. `draft` shows the
    author's draft (the Creation Center's preview) and falls back to what is published."""
    from .models import LessonExperience

    row = LessonExperience.objects.filter(lesson_id=lesson["id"], active=True).first()
    if row is None:
        return None
    parts = parts_of(row.draft) if draft and parts_of(row.draft) else parts_of(row.config)
    blocks = {b["id"]: b for b in lesson.get("blocks", [])}
    shown = []
    for part in parts:
        if part_problems(part, blocks, (code,)):
            continue  # this part no longer fits the lesson as it is: the rest still shows
        part = dict(part)
        if "real" in part:
            part["real"] = part["real"].get(code) or next(iter(part["real"].values()), "")
        shown.append(part)
    if not shown:
        return None
    return {"parts": shown, "words": {key: t[f"x_{key}"] for key in WORDS}}


def _plain(text, size=90):
    from html import unescape

    return " ".join(unescape(re.sub(r"<[^>]+>", " ", text or "")).split())[:size]


def _names(lesson):
    """What the Creation Center calls each block a part can point at, in the course's first language: shown wherever
    the language being written does not have its own words yet."""
    found = {}
    for b in lesson.get("blocks", []):
        data = b["data"]
        if b["kind"] == "question":
            found[b["id"]] = {"name": _plain(data.get("prompt") or data.get("situation")), "situation": bool(data.get("situation")),
                              "options": {o["key"]: _plain(o.get("text")) for o in data.get("options", [])}}
        elif b["kind"] == "notice":
            found[b["id"]] = {"name": _plain(data.get("html"))}
        elif b["kind"] == "details":
            found[b["id"]] = {"name": _plain(" ".join(i.get("title", "") for i in data.get("items", [])))}
    return found


def studio_state(lessons, languages, published_lessons):
    """The Creation Center's view of every lesson's experience: draft, published, what it can offer, and problems."""
    from .models import LessonExperience

    rows = {r.lesson_id: r for r in LessonExperience.objects.filter(lesson_id__in=[x["id"] for x in lessons])}
    found = {}
    for lesson in lessons:
        row = rows.get(lesson["id"])
        draft = parts_of(row.draft) if row else []
        published = parts_of(row.config) if row else []
        found[lesson["id"]] = {
            "draft": draft, "published": published, "changed": draft != published,
            "offered": offered(lesson), "problems": problems(draft, lesson, languages),
            "live": bool(published) and lesson["id"] in published_lessons,
            "published_at": row.published_at.isoformat() if row and row.published_at else None,
            "names": _names(lesson),
        }
    return found
