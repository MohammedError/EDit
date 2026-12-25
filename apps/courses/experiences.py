"""Designed experiences over one lesson's own content (docs/academy/experience/verification-lab.md).

An experience never changes what a lesson says, asks or records. It reads the lesson's own blocks and shows them
through a designed model (the first is the channel map of "real and formal verification"). Its configuration
(`LessonExperience.config`) names the lesson's blocks by key; before anything is shown it is checked against the lesson
as published, and a configuration that no longer fits (a later version changed the blocks) is ignored, so the lesson
then appears exactly as any other.

The channel map's configuration:
    {"scenes": [
        {"type": "message", "block": <question key>, "real": {"ar": ..., "en": ...}, "routes": {<option key>: "known" | "same" | "act"}},
        {"type": "compare", "blocks": [<notice key>, <notice key>], "real": {...}},
        {"type": "rule", "block": <notice key>, "real": {...}},
    ]}
- message: the question's situation arrives through its channel; once answered, the chosen option is drawn as a route:
  "known" through a channel the employee already knows to the real party, "same" back through the message's own channel
  to whoever sent it, "act" straight to what the message asks. "real" names the real party in the lesson's own words.
- compare: two notices become the two states of the model, explored by the learner.
- rule: a notice that closes the lesson, shown with the model in its final state.
"""

ROUTES = ("known", "same", "act")
LANGUAGES = ("ar", "en")


def channels_problems(config, lesson):
    """Codes for whatever keeps this configuration from fitting this lesson. Empty: it fits."""
    blocks = {b["id"]: b for b in lesson.get("blocks", [])}
    scenes = config.get("scenes") if isinstance(config, dict) else None
    if not isinstance(scenes, list) or not scenes:
        return ["no_scenes"]
    found = []
    for scene in scenes:
        kind = scene.get("type") if isinstance(scene, dict) else None
        if kind == "message":
            block = blocks.get(scene.get("block"))
            if not block or block["kind"] != "question" or not block["data"].get("situation"):
                found.append("message_block")
                continue
            routes = scene.get("routes") if isinstance(scene.get("routes"), dict) else {}
            if set(routes) != {o["key"] for o in block["data"]["options"]} or any(r not in ROUTES for r in routes.values()):
                found.append("message_routes")
        elif kind == "compare":
            keys = scene.get("blocks")
            if not isinstance(keys, list) or len(keys) != 2 or any((blocks.get(k) or {}).get("kind") != "notice" for k in keys):
                found.append("compare_blocks")
        elif kind == "rule":
            if (blocks.get(scene.get("block")) or {}).get("kind") != "notice":
                found.append("rule_block")
        else:
            found.append("scene_type")
            continue
        real = scene.get("real") if isinstance(scene.get("real"), dict) else {}
        if not all(isinstance(real.get(code), str) and real[code].strip() for code in LANGUAGES):
            found.append("real_party")
    return found


def for_lesson(lesson, code, t):
    """The designed experience of this lesson as the page needs it, in the language it is read in, or None."""
    from .models import LessonExperience

    row = LessonExperience.objects.filter(lesson_id=lesson["id"], active=True).first()
    if row is None or row.kind != LessonExperience.Kind.CHANNELS or channels_problems(row.config, lesson):
        return None
    scenes = []
    for scene in row.config["scenes"]:
        shown = {k: v for k, v in scene.items() if k != "real"}
        if "real" in scene:
            shown["real"] = scene["real"].get(code) or scene["real"]["ar"]
        scenes.append(shown)
    words = {key: t[f"x_{key}"] for key in ("map", "you", "channel_message", "channel_known", "faker", "arrives", "compare_hint")}
    return {"kind": row.kind, "scenes": scenes, "words": words}
