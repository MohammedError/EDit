"""The awareness experience content, loaded from content/awareness/*.json.

The JSON files are the single source of truth for scenes, questions and sources. The server keeps the answer key
and the explanations; the public bundle given to the live frontend never contains either.
"""

import copy
import hashlib
import json
import re
from datetime import date
from functools import lru_cache
from pathlib import Path

from django.conf import settings

CONTENT_DIR = Path(settings.BASE_DIR) / "content" / "awareness"
EXPERIENCE_FILE = CONTENT_DIR / "experience.json"
SOURCES_FILE = CONTENT_DIR / "sources.json"

LANGS = ("ar", "en")
KEY_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
PLACEHOLDER_RE = re.compile(r"\{([a-z_]+)\}")
ALLOWED_PLACEHOLDERS = {"report_contact"}
# Each situation type has its own fields, rendered by the frontend (web/src/js/scenes.js):
#   sms      from {text, item?}, time, parts [{text, item?}]      a text message whose pieces can be tapped
#   call     caller, number, lines [{who, text}]                   an incoming call transcript
#   notice   sender, headline, text, aside                         an email or notice from a service
#   links    context                                               a set of addresses (the interaction lists them)
#   signin   address, status, note                                 a page the person has just used
SITUATION_TYPES = {"sms", "call", "notice", "links", "signin"}
SITUATION_FIELDS = {
    "sms": ("from", "time", "parts"), "call": ("caller", "number", "lines"), "notice": ("sender", "headline", "text"),
    "links": ("context",), "signin": ("address", "status"),
}
SCENES_MIN, SCENES_MAX = 4, 5
QUESTIONS_MIN, QUESTIONS_MAX = 3, 5
# Hard limits keep every screen short enough to read in seconds on a phone.
MAX_CHARS = {"headline": 90, "body": 320, "action": 170, "prompt": 220, "explain": 220}


class ContentError(ValueError):
    pass


def _read(path):
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def _strings(value):
    """Every string nested inside value (for placeholder checks)."""
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for item in value.values():
            yield from _strings(item)
    elif isinstance(value, list):
        for item in value:
            yield from _strings(item)


def _check_text(errors, where, value, limit_key=None):
    if not isinstance(value, str) or not value.strip():
        errors.append(f"{where}: missing text")
        return
    limit = MAX_CHARS.get(limit_key or "")
    if limit and len(value) > limit:
        errors.append(f"{where}: {len(value)} characters (max {limit})")


def _validate_interaction(errors, where, interaction, keys_by_lang):
    kind = interaction.get("type")
    if kind == "spot":
        items = interaction.get("items") or []
        if len(items) < 2:
            errors.append(f"{where}: a 'spot' interaction needs at least two items")
        if not any(item.get("risk") is True for item in items):
            errors.append(f"{where}: no item is marked as a risk")
        for item in items:
            _check_text(errors, f"{where}.{item.get('key')}.label", item.get("label"))
            _check_text(errors, f"{where}.{item.get('key')}.note", item.get("note"))
        _check_text(errors, f"{where}.done", interaction.get("done"))
        keys = [item.get("key") for item in items]
    elif kind == "order":
        items = interaction.get("items") or []
        if not 3 <= len(items) <= 5:
            errors.append(f"{where}: an 'order' interaction needs 3-5 steps (listed in the right order)")
        for item in items:
            _check_text(errors, f"{where}.{item.get('key')}.label", item.get("label"))
        _check_text(errors, f"{where}.done", interaction.get("done"))
        keys = [item.get("key") for item in items]
    elif kind == "choose":
        options = interaction.get("options") or []
        if not 2 <= len(options) <= 4:
            errors.append(f"{where}: a 'choose' interaction needs 2-4 options")
        if sum(1 for option in options if option.get("correct") is True) != 1:
            errors.append(f"{where}: exactly one option must be correct")
        for option in options:
            _check_text(errors, f"{where}.{option.get('key')}.label", option.get("label"))
            _check_text(errors, f"{where}.{option.get('key')}.feedback", option.get("feedback"))
        keys = [option.get("key") for option in options]
    else:
        errors.append(f"{where}: unknown interaction type {kind!r}")
        return
    _check_text(errors, f"{where}.prompt", interaction.get("prompt"), "prompt")
    if len(set(keys)) != len(keys) or not all(isinstance(k, str) and KEY_RE.match(k) for k in keys):
        errors.append(f"{where}: item keys must be unique slugs")
    keys_by_lang.append((kind, keys))


def validate(data, sources):
    """Return a list of human-readable problems (empty when the content is valid)."""
    errors = []
    source_ids = {s.get("id") for s in sources.get("sources", [])}
    for source in sources.get("sources", []):
        if source.get("status") not in {"current", "archived", "editorial"}:
            errors.append(f"source {source.get('id')}: unknown status")
        if source.get("status") != "editorial" and not str(source.get("url", "")).startswith("https://"):
            errors.append(f"source {source.get('id')}: needs an https URL")
        if not source.get("supports"):
            errors.append(f"source {source.get('id')}: list the claims it supports")

    if data.get("schema") != 1:
        errors.append("schema must be 1")
    if not KEY_RE.match(str(data.get("slug", ""))):
        errors.append("slug must be a lowercase slug")
    if not str(data.get("version", "")).strip():
        errors.append("version is required")
    try:
        date.fromisoformat(str(data.get("reviewed_on")))
    except ValueError:
        errors.append("reviewed_on must be an ISO date")
    for lang in LANGS:
        _check_text(errors, f"title.{lang}", (data.get("title") or {}).get(lang))

    scenes = data.get("scenes") or []
    if not SCENES_MIN <= len(scenes) <= SCENES_MAX:
        errors.append(f"there must be {SCENES_MIN}-{SCENES_MAX} scenes")
    scene_keys = [s.get("key") for s in scenes]
    if len(set(scene_keys)) != len(scene_keys) or not all(isinstance(k, str) and KEY_RE.match(k) for k in scene_keys):
        errors.append("scene keys must be unique slugs")
    for scene in scenes:
        key = scene.get("key")
        missing = [s for s in scene.get("sources", []) if s not in source_ids]
        if not scene.get("sources"):
            errors.append(f"scene {key}: cite at least one source")
        if missing:
            errors.append(f"scene {key}: unknown sources {missing}")
        interaction_keys = []
        situation_types = set()
        for lang in LANGS:
            block = scene.get(lang) or {}
            where = f"scene {key}.{lang}"
            _check_text(errors, f"{where}.title", block.get("title"))
            _check_text(errors, f"{where}.headline", block.get("headline"), "headline")
            _check_text(errors, f"{where}.action", block.get("action"), "action")
            body = block.get("body") or []
            if not 1 <= len(body) <= 3:
                errors.append(f"{where}.body: use 1-3 short paragraphs")
            for i, paragraph in enumerate(body):
                _check_text(errors, f"{where}.body[{i}]", paragraph, "body")
            situation = block.get("situation") or {}
            situation_types.add(situation.get("type"))
            if situation.get("type") not in SITUATION_TYPES:
                errors.append(f"{where}.situation: unknown type {situation.get('type')!r}")
            _check_text(errors, f"{where}.situation.label", situation.get("label"))
            for field in SITUATION_FIELDS.get(situation.get("type"), ()):
                if not situation.get(field):
                    errors.append(f"{where}.situation: a {situation.get('type')} needs '{field}'")
            if block.get("interaction"):
                _validate_interaction(errors, f"{where}.interaction", block["interaction"], interaction_keys)
                # Tappable pieces of a situation must point at items of the interaction.
                pieces = list(situation.get("parts") or []) + [situation.get("from") or {}]
                known = {item.get("key") for item in block["interaction"].get("items") or []}
                for piece in pieces:
                    if isinstance(piece, dict) and piece.get("item") and piece["item"] not in known:
                        errors.append(f"{where}.situation: piece points at unknown item {piece['item']!r}")
        if len(situation_types) != 1:
            errors.append(f"scene {key}: Arabic and English situations must be the same type")
        if len(interaction_keys) not in (0, len(LANGS)) or (interaction_keys and interaction_keys[0] != interaction_keys[1]):
            errors.append(f"scene {key}: Arabic and English interactions must match (type and keys)")

    questions = data.get("questions") or []
    if not QUESTIONS_MIN <= len(questions) <= QUESTIONS_MAX:
        errors.append(f"there must be {QUESTIONS_MIN}-{QUESTIONS_MAX} questions")
    question_keys = [q.get("key") for q in questions]
    if len(set(question_keys)) != len(question_keys) or not all(isinstance(k, str) and KEY_RE.match(k) for k in question_keys):
        errors.append("question keys must be unique slugs")
    for question in questions:
        key = question.get("key")
        if question.get("scene") not in scene_keys:
            errors.append(f"question {key}: unknown scene {question.get('scene')!r}")
        option_sets = []
        for lang in LANGS:
            block = question.get(lang) or {}
            where = f"question {key}.{lang}"
            _check_text(errors, f"{where}.prompt", block.get("prompt"), "prompt")
            _check_text(errors, f"{where}.explain", block.get("explain"), "explain")
            options = block.get("options") or {}
            if not 2 <= len(options) <= 4:
                errors.append(f"{where}: needs 2-4 options")
            for option_key, label in options.items():
                if not KEY_RE.match(option_key):
                    errors.append(f"{where}: option key {option_key!r} must be a slug")
                _check_text(errors, f"{where}.options.{option_key}", label)
            option_sets.append(list(options))
        if option_sets and any(s != option_sets[0] for s in option_sets):
            errors.append(f"question {key}: Arabic and English options must use the same keys in the same order")
        if option_sets and question.get("answer") not in option_sets[0]:
            errors.append(f"question {key}: the answer must be one of the options")

    pass_mark = data.get("pass_mark")
    if not isinstance(pass_mark, int) or not 1 <= pass_mark <= len(questions):
        errors.append("pass_mark must be between 1 and the number of questions")

    for text in _strings({"scenes": scenes, "questions": questions}):
        unknown = set(PLACEHOLDER_RE.findall(text)) - ALLOWED_PLACEHOLDERS
        if unknown:
            errors.append(f"unknown placeholder(s) {sorted(unknown)} in: {text[:60]}")
    return errors


def fingerprint(data):
    raw = json.dumps(data, sort_keys=True, ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


@lru_cache(maxsize=1)
def load():
    """The validated content. Cached for the life of the process; treat the result as read-only."""
    data = _read(EXPERIENCE_FILE)
    errors = validate(data, _read(SOURCES_FILE))
    if errors:
        raise ContentError("Awareness content is invalid: " + "; ".join(errors))
    data = dict(data)
    data["hash"] = fingerprint(data)
    return data


def load_sources():
    return _read(SOURCES_FILE)


def scene_keys(data=None):
    return [scene["key"] for scene in (data or load())["scenes"]]


def question_keys(data=None):
    return [question["key"] for question in (data or load())["questions"]]


def question(key, data=None):
    for item in (data or load())["questions"]:
        if item["key"] == key:
            return item
    return None


def report_contact(lang):
    if lang == "en":
        return settings.AWARENESS_REPORT_CONTACT_EN
    return settings.AWARENESS_REPORT_CONTACT_AR


def fill(text, lang):
    """Replace {report_contact} with the configured contact for the language."""
    return str(text).replace("{report_contact}", report_contact(lang))


def explanation(question_key):
    item = question(question_key)
    return {lang: fill(item[lang]["explain"], lang) for lang in LANGS}


def public_bundle(*, include_answers=False, data=None):
    """Content for the frontend. Live builds never include the answer key or the explanations (they come from the
    API after an answer is locked); demo builds include them because they run without a server."""
    bundle = copy.deepcopy(data or load())
    bundle.pop("hash", None)
    if not include_answers:
        for item in bundle["questions"]:
            item.pop("answer", None)
            for lang in LANGS:
                item[lang].pop("explain", None)
    return bundle
