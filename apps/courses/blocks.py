"""What a lesson is made of. Each kind says what a new one holds, how its data is cleaned, what is still missing
before it can be published, what the learner's page may know, and (for questions) how an answer is marked."""

import uuid

from .richtext import clean_html

CONTENT_KINDS = ("text", "image", "file", "notice", "steps", "details", "scenario", "sources", "divider")
ACTIVITY_KINDS = ("question", "checklist", "acknowledgment")
KINDS = CONTENT_KINDS + ACTIVITY_KINDS
QUESTION_MODES = ("single", "multiple", "truefalse")
MAX_ITEMS = 40
SCENARIO_ENDINGS = ("good", "poor")  # a scene that ends the scenario, and how well
MAX_SCENES = 12


def new_key():
    return uuid.uuid4().hex[:8]


def _text(value, limit):
    return value.replace("\x00", "")[:limit] if isinstance(value, str) else ""


def _int(value, low, high):
    if isinstance(value, bool) or not isinstance(value, int):
        return None
    return value if low <= value <= high else None


def _items(value, fields):
    """Rows with a stable key. Unknown fields are dropped; duplicate or odd keys are replaced."""
    rows, seen = [], set()
    for raw in (value if isinstance(value, list) else [])[:MAX_ITEMS]:
        if not isinstance(raw, dict):
            continue
        key = raw.get("key")
        if not (isinstance(key, str) and key.isalnum() and len(key) <= 16) or key in seen:
            key = new_key()
        seen.add(key)
        rows.append({"key": key, **{name: clean(raw.get(name)) for name, clean in fields.items()}})
    return rows


def default_data(kind, language="ar"):
    blank = {
        "text": {"html": ""},
        "image": {"asset": None, "alt": "", "decorative": False, "caption": ""},
        "file": {"asset": None, "label": ""},
        "notice": {"html": ""},
        "steps": {"items": [{"text": ""}, {"text": ""}]},
        "details": {"items": [{"title": "", "html": ""}]},
        "scenario": {"scenes": [{"key": "start", "text": ""}, {"key": "good", "text": "", "ending": "good"},
                                {"key": "poor", "text": "", "ending": "poor"}],
                     "choices": [{"key": "c1", "scene": "start", "text": "", "feedback": "", "to": "good"},
                                 {"key": "c2", "scene": "start", "text": "", "feedback": "", "to": "poor"}]},
        "divider": {},
        "sources": {"items": [{"title": ""}]},
        "question": {"mode": "single", "options": [{"text": ""}, {"text": ""}], "points": 1, "required": True},
        "checklist": {"items": [{"text": ""}, {"text": ""}], "required": True},
        "acknowledgment": {"statement": "", "required": True},
    }[kind]
    return clean_data(kind, blank)


def clean_data(kind, data):
    """Normalise what the editor sent. Incomplete is fine (it is a draft); unsafe or unknown never gets stored."""
    data = data if isinstance(data, dict) else {}
    line = lambda limit: (lambda v: _text(v, limit))  # noqa: E731
    if kind in {"text", "notice"}:
        # A reveal waits for the learner to answer the practice question before it (predict, then see what happened).
        # Only "on" is stored, so every existing block reads as it always did.
        cleaned = {"html": clean_html(data.get("html"))}
        if data.get("reveal") is True:
            cleaned["reveal"] = True
        return cleaned
    if kind == "image":
        return {"asset": _asset(data), "alt": _text(data.get("alt"), 300), "caption": _text(data.get("caption"), 300),
                "decorative": data.get("decorative") is True}
    if kind == "file":
        return {"asset": _asset(data), "label": _text(data.get("label"), 200)}
    if kind == "steps":
        # Practising the order is on unless the author turns it off; only "off" is stored, so every existing block keeps it.
        steps = {"items": _items(data.get("items"), {"text": line(600)})}
        if data.get("practice") is False:
            steps["practice"] = False
        return steps
    if kind == "details":
        return {"items": _items(data.get("items"), {"title": line(200), "html": clean_html})}
    if kind == "scenario":
        # A branching scenario: scenes (the first is where it starts) and choices, each in one scene and leading to
        # another. Kept as two flat lists so that every language shares the structure (language.py). A link to a scene
        # that is gone is emptied, never guessed; a choice whose scene is gone is dropped.
        scenes = _items(data.get("scenes"), {"text": line(1500), "ending": lambda v: v if v in SCENARIO_ENDINGS else ""})[:MAX_SCENES]
        keys = {s["key"] for s in scenes}
        key_of = lambda v: v if isinstance(v, str) and v in keys else ""  # noqa: E731
        choices = [c for c in _items(data.get("choices"), {"scene": key_of, "text": line(400), "feedback": line(800), "to": key_of})
                   if c["scene"]]
        return {"scenes": scenes, "choices": choices}
    if kind == "divider":
        return {}
    if kind == "sources":
        return {"items": _items(data.get("items"), {"title": line(300), "publisher": line(200), "url": _url,
                                                    "date": line(60), "note": line(400)})}
    if kind == "question":
        mode = data.get("mode") if data.get("mode") in QUESTION_MODES else "single"
        options = _items(data.get("options"), {"text": line(400), "correct": lambda v: v is True, "feedback": line(600)})
        if mode != "multiple":  # one right answer: keep the first marked one
            marked = [o for o in options if o["correct"]]
            for option in marked[1:]:
                option["correct"] = False
        return {
            "mode": mode, "situation": _text(data.get("situation"), 2000), "prompt": _text(data.get("prompt"), 600),
            "options": options, "explanation": _text(data.get("explanation"), 1500), "cue": _cue(data.get("cue")),
            "points": _int(data.get("points"), 1, 100) or 1, "attempts": _int(data.get("attempts"), 1, 20),
            "required": data.get("required") is not False,
        }
    if kind == "checklist":
        return {"prompt": _text(data.get("prompt"), 400), "items": _items(data.get("items"), {"text": line(400)}),
                "required": data.get("required") is not False}
    if kind == "acknowledgment":
        return {"statement": _text(data.get("statement"), 1000), "required": data.get("required") is not False}
    raise ValueError(f"Unknown block kind {kind}")


# The painted cue (docs/academy/experience/decisions.md, D8): the few words of a question's situation that should have
# decided it, painted in the situation once the answer is settled. Each line is one phrase, copied from the situation.
CUE_PHRASES = 3


def _cue(value):
    """At most CUE_PHRASES distinct phrases, one per line, each on a single line of the situation."""
    found = []
    for phrase in _text(value, 400).split("\n"):
        phrase = " ".join(phrase.split())
        if phrase and phrase not in found:
            found.append(phrase)
    return "\n".join(found[:CUE_PHRASES])


def cue_phrases(data):
    return [p for p in (data.get("cue") or "").split("\n") if p]


def cue_missing(data):
    """Phrases of the cue that are not found word for word in the situation (they could never be painted)."""
    situation = data.get("situation") or ""
    return [p for p in cue_phrases(data) if p not in situation]


def _url(value):
    """Only an http or https address is kept; anything else (javascript:, data:, a typo) is dropped."""
    from urllib.parse import urlsplit

    text = _text(value, 600).strip()
    try:
        parts = urlsplit(text)
    except ValueError:
        return ""
    return text if parts.scheme in ("http", "https") and parts.netloc and " " not in text else ""


def _asset(data):
    try:
        return str(uuid.UUID(str(data.get("asset"))))
    except ValueError:
        return None


def problems(kind, data, assets):
    """Codes for what stops this block from being published. `assets` maps asset id to its kind."""
    found = []
    items = data.get("items", [])
    if kind in {"text", "notice"} and not data["html"]:
        found.append("text_empty")
    elif kind == "image":
        if assets.get(data["asset"]) != "image":
            found.append("image_missing")
        elif not data["decorative"] and not data["alt"].strip():
            found.append("image_alt")
    elif kind == "file" and assets.get(data["asset"]) != "file":
        found.append("file_missing")
    elif kind in {"steps", "checklist"}:
        if not items or any(not i["text"].strip() for i in items):
            found.append("items_empty")
    elif kind == "details":
        if not items or any(not i["title"].strip() or not i["html"] for i in items):
            found.append("details_empty")
    elif kind == "scenario":
        found.extend(scenario_problems(data))
    elif kind == "question":
        options = data["options"]
        if not data["prompt"].strip():
            found.append("question_prompt")
        if len(options) < 2 or any(not o["text"].strip() for o in options):
            found.append("question_options")
        elif not any(o["correct"] for o in options):
            found.append("question_answer")
        if cue_missing(data):
            found.append("question_cue")
    elif kind == "acknowledgment" and not data["statement"].strip():
        found.append("statement_empty")
    elif kind == "sources" and (not items or any(not i["title"].strip() for i in items)):
        found.append("sources_empty")
    return found


def scenario_problems(data):
    """What keeps a branching scenario from being played through: an empty scene, a decision with fewer than two
    complete choices, a choice leading nowhere (or back to its own scene), a scene nobody reaches, or no good outcome
    that can be reached from the start."""
    scenes, choices = data.get("scenes", []), data.get("choices", [])
    if not scenes:
        return ["scenario_empty"]
    found = []
    if any(not s["text"].strip() for s in scenes):
        found.append("scenario_empty")
    of = {s["key"]: [c for c in choices if c["scene"] == s["key"]] for s in scenes}
    deciding = [s for s in scenes if not s["ending"]]
    if any(len(of[s["key"]]) < 2 or any(not c["text"].strip() or not c["feedback"].strip() for c in of[s["key"]]) for s in deciding):
        found.append("scenario_choices")
    if any(not c["to"] or c["to"] == c["scene"] for s in deciding for c in of[s["key"]]):
        found.append("scenario_links")
    reached, waiting = {scenes[0]["key"]}, [scenes[0]["key"]]
    while waiting:
        here = waiting.pop()
        for c in of.get(here, []):
            if c["to"] and c["to"] not in reached and not next(s for s in scenes if s["key"] == here)["ending"]:
                reached.add(c["to"])
                waiting.append(c["to"])
    if len(reached) < len(scenes):
        found.append("scenario_unreachable")
    if not any(s["ending"] == "good" and s["key"] in reached for s in scenes):
        found.append("scenario_ending")
    return found


def excerpt(kind, data):
    """A few words that help an author recognise a block in a list."""
    import re
    from html import unescape

    rows = data.get("items") or data.get("scenes") or [{}]
    text = (data.get("html") or data.get("prompt") or data.get("statement") or data.get("alt") or data.get("label")
            or rows[0].get("text") or rows[0].get("title") or "")
    return unescape(re.sub(r"<[^>]+>", " ", text)).strip()[:80]


def public_data(kind, data):
    """The learner's copy. Which option is right, and why, stays on the server until it has marked an answer."""
    if kind != "question":
        return data
    return {
        "mode": data["mode"], "situation": data["situation"], "prompt": data["prompt"], "points": data["points"],
        "attempts": data["attempts"], "required": data["required"],
        "options": [{"key": o["key"], "text": o["text"]} for o in data["options"]],
    }


class InvalidAnswer(ValueError):
    pass


def mark(data, chosen):
    """Mark an answer to a question: `chosen` is a list of option keys."""
    keys = {o["key"] for o in data["options"]}
    if not isinstance(chosen, list) or not chosen or not all(isinstance(k, str) and k in keys for k in chosen):
        raise InvalidAnswer
    chosen = set(chosen)
    if data["mode"] != "multiple" and len(chosen) != 1:
        raise InvalidAnswer
    right = {o["key"] for o in data["options"] if o["correct"]}
    passed = bool(right) and chosen == right
    return {
        "passed": passed, "score": data["points"] if passed else 0, "points": data["points"],
        "feedback": [{"key": o["key"], "text": o["feedback"]} for o in data["options"]
                     if o["key"] in chosen and o["feedback"].strip()],
        "explanation": data["explanation"], "cue": cue_phrases(data),
    }
