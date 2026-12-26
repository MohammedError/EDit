"""Builds a program written in docs/academy/programs/<name>.py as a draft course in the Studio.

It goes through the Studio's own operations (services.apply), exactly the path the editor takes, so what it writes is
what an author would have typed: first language Arabic, English beside it in the same course, nothing published and
nothing assigned. Run it from the project root with:

    PROGRAM=ai_at_work OWNER=<author email> python manage.py shell -c "exec(open('docs/academy/programs/build.py', encoding='utf-8').read())"
A draft of the same title that was never published is replaced; a course that has ever been published is left alone.
To prepare the next version of a published course, add NEXT_VERSION=1: its draft is rebuilt in place and the owner
publishes it from the Studio, while the published versions and everyone's progress stay as they are.
"""
import html as _html
import os
import re

# ---- Writing helpers used by the program files ---------------------------------------------------------------

LINK = re.compile(r"\[\[(\S+) ([^\]]+)\]\]")


def T(ar, en):
    """Words in both languages. Line breaks are kept (a summary is several short lines); spaces are tidied."""
    return {"ar": _plain(ar), "en": _plain(en)}


def _lines(text):
    return [" ".join(line.split()) for line in text.strip().split("\n") if line.strip()]


def _inline(line):
    out, last = [], 0
    for m in LINK.finditer(line):
        out.append(_html.escape(line[last:m.start()], quote=False))
        out.append(f'<a href="{_html.escape(m.group(1))}">{_html.escape(m.group(2), quote=False)}</a>')
        last = m.end()
    out.append(_html.escape(line[last:], quote=False))
    return "".join(out)


def _rich(text):
    parts = []
    for line in _lines(text):
        parts.append(f"<h3>{_html.escape(line[3:], quote=False)}</h3>" if line.startswith("## ") else f"<p>{_inline(line)}</p>")
    return "".join(parts)


def _plain(text):
    """Several short lines kept as lines (the learner page keeps the breaks)."""
    return "\n".join(_lines(text))


def _shown(kind, ar, en, reveal):
    """A paragraph, or with reveal=True one that waits until the learner answers the practice question before it."""
    flag = {"reveal": True} if reveal else {}
    return {"kind": kind, "ar": {"html": _rich(ar), **flag}, "en": {"html": _rich(en), **flag}}


def text(ar, en, reveal=False):
    return _shown("text", ar, en, reveal)


def notice(ar, en, reveal=False):
    return _shown("notice", ar, en, reveal)


def steps(ar, en):
    a, e = _lines(ar), _lines(en)
    assert len(a) == len(e), ("steps differ", a, e)
    return {"kind": "steps", "ar": {"items": [{"key": f"s{i}", "text": x} for i, x in enumerate(a)]},
            "en": {"items": [{"key": f"s{i}", "text": x} for i, x in enumerate(e)]}}


def details(*rows):
    """rows: (title_ar, title_en, body_ar, body_en)"""
    return {"kind": "details",
            "ar": {"items": [{"key": f"d{i}", "title": " ".join(r[0].split()), "html": _rich(r[2])} for i, r in enumerate(rows)]},
            "en": {"items": [{"key": f"d{i}", "title": " ".join(r[1].split()), "html": _rich(r[3])} for i, r in enumerate(rows)]}}


def scene(key, ar, en, ending="", choices=()):
    """One scene of a branching scenario: what happens, and either its choices or how it ends ("good" or "poor")."""
    return {"key": key, "ar": _plain(ar), "en": _plain(en), "ending": ending, "choices": list(choices)}


def choice(ar, en, feedback_ar, feedback_en, to):
    """A choice in a scene: its words, what follows from it, and the key of the scene it leads to."""
    return {"ar": " ".join(ar.split()), "en": " ".join(en.split()), "fa": _plain(feedback_ar), "fe": _plain(feedback_en), "to": to}


def scenario(*scenes):
    """A branching scenario from scene(...) rows; the first scene is where it starts."""
    def side(words, said):
        return {"scenes": [{"key": s["key"], "text": s[words], "ending": s["ending"]} for s in scenes],
                "choices": [{"key": f"{s['key']}c{i}", "scene": s["key"], "text": c[words], "feedback": c[said], "to": c["to"]}
                            for s in scenes for i, c in enumerate(s["choices"])]}
    return {"kind": "scenario", "ar": side("ar", "fa"), "en": side("en", "fe")}


def option(ar, en, feedback_ar, feedback_en, correct=False):
    return {"ar": " ".join(ar.split()), "en": " ".join(en.split()), "correct": correct,
            "fa": _plain(feedback_ar), "fe": _plain(feedback_en)}


def question(prompt, options, explanation=None, situation=None, mode="single", points=1, attempts=None, required=True,
             cue=None):
    """`cue`: S(ar, en) with the words of the situation that decide the question, one phrase a line (at most three),
    copied exactly. They are painted in the situation once the answer is settled (decisions.md D8)."""
    def side(code, fb):
        return {"mode": mode, "situation": _plain(situation[code]) if situation else "", "prompt": prompt[code],
                "options": [{"key": f"o{i}", "text": o[code], "correct": o["correct"], "feedback": o[fb]} for i, o in enumerate(options)],
                "explanation": _plain(explanation[code]) if explanation else "", "cue": _plain(cue[code]) if cue else "",
                "points": points, "attempts": attempts, "required": required}
    return {"kind": "question", "ar": side("ar", "fa"), "en": side("en", "fe")}


def practice(prompt, options, explanation=None, situation=None, mode="single", cue=None):
    """A check inside a lesson: feedback straight away, as many tries as wanted, never counted in the result."""
    return question(prompt, options, explanation, situation, mode, points=1, attempts=None, required=False, cue=cue)


def S(ar, en):
    """Situation or explanation text in both languages, kept as short lines."""
    return {"ar": ar, "en": en}


def checklist(prompt, items_ar, items_en, required=True):
    a, e = _lines(items_ar), _lines(items_en)
    assert len(a) == len(e)
    return {"kind": "checklist",
            "ar": {"prompt": prompt["ar"], "items": [{"key": f"c{i}", "text": x} for i, x in enumerate(a)], "required": required},
            "en": {"prompt": prompt["en"], "items": [{"key": f"c{i}", "text": x} for i, x in enumerate(e)], "required": required}}


def sources(*refs):
    """refs: (title, publisher_ar, publisher_en, url[, date_ar, date_en]). A sources element: the reference's own title,
    who published it, its link and when it was published or read, in both languages; the link is shared."""
    def items(code):
        rows = []
        for i, ref in enumerate(refs):
            title, pub_ar, pub_en, url = ref[:4]
            date_ar, date_en = (ref[4], ref[5]) if len(ref) > 4 else (SEEN_AR, SEEN_EN)
            rows.append({"key": f"r{i}", "title": " ".join(title.split()), "publisher": pub_ar if code == "ar" else pub_en,
                         "url": url, "date": date_ar if code == "ar" else date_en, "note": ""})
        return {"items": rows}
    return {"kind": "sources", "ar": items("ar"), "en": items("en")}


SEEN_AR, SEEN_EN = "اطلع عليه 23 ديسمبر 2026", "Accessed 23 December 2026"


def lesson(title, *blocks):
    return {"title": title, "blocks": list(blocks)}


def module(title, *lessons):
    return {"title": title, "lessons": list(lessons)}


# ---- Checking: no punctuation, symbols or diacritics in anything a person reads -----------------------------------

BANNED = re.compile("[.,:;!?\\-\u2013\u2014/\\\\()\\[\\]{}\"'\u00ab\u00bb\u201c\u201d\u2018\u2019`\u2022\u00b7*#|\u2026_~%&@^=+<>]"
                    "|[\u060c\u061b\u061f\u066a\u06d4]|[\u064b-\u0652\u0670]|[\U0001F000-\U0001FAFF\u2600-\u27BF]")


def visible(value):
    """What a reader sees of a stored value: tags (and link addresses inside them) removed, entities decoded."""
    return _html.unescape(re.sub(r"<[^>]+>", " ", value))


def check(program):
    found = []

    def walk(value, where):
        if isinstance(value, str):
            hit = BANNED.search(visible(value))
            if hit:
                found.append((where, hit.group(), visible(value)[:90]))
        elif isinstance(value, dict):
            for k, v in value.items():
                if k not in ("key", "mode", "kind", "purpose", "cover", "url"):
                    walk(v, f"{where}.{k}")
        elif isinstance(value, list):
            for i, v in enumerate(value):
                walk(v, f"{where}[{i}]")
    walk(program, "program")
    return found


# ---- Fair answer positions --------------------------------------------------------------------------------------

def balance(program, seed="academy"):
    """Spread the right answer of every one answer question evenly over the positions, in an order nobody can predict.
    Both languages move together because they share option keys."""
    import random

    singles = [b for m in program["modules"] for les in m["lessons"] for b in les["blocks"]
               if b["kind"] == "question" and b["ar"]["mode"] != "multiple"]
    rng = random.Random(seed + program["title"]["en"])
    targets = []
    for b in singles:
        n = len(b["ar"]["options"])
        targets.append(n)
    order = list(range(len(singles)))
    rng.shuffle(order)
    for rank, index in enumerate(order):
        b = singles[index]
        n = targets[index]
        want = rank % n
        right = next(i for i, o in enumerate(b["ar"]["options"]) if o["correct"])
        for code in ("ar", "en"):
            opts = b[code]["options"]
            item = opts.pop(right)
            others = opts[:]
            rng_local = random.Random(seed + b["ar"]["prompt"] + b["ar"]["situation"])
            rng_local.shuffle(others)
            others.insert(want, item)
            b[code]["options"] = others
    return program


# ---- Building ---------------------------------------------------------------------------------------------------

def build(program, owner_email, next_version=False):
    """Build the program as a draft. A never-published draft of the same title is replaced; a published course is left
    alone unless `next_version` is set (NEXT_VERSION=1): then its draft is rebuilt in place, inside the same course, so
    the owner can review it and publish the next version from the Studio. Published versions, enrolments, attempts and
    certificates are never touched, and learners stay on the version they began until someone moves them."""
    from django.contrib.auth import get_user_model
    from django.db import transaction

    from apps.courses import services
    from apps.courses.models import Block, Course, Lesson, Module

    owner = get_user_model().objects.get(email__iexact=owner_email)
    balance(program)
    found = check(program)
    if found:
        raise SystemExit("Punctuation or symbols in visible text:\n" + "\n".join(map(str, found[:40])))
    title_ar = program["title"]["ar"]
    with transaction.atomic():
        if next_version:
            published = [c for c in Course.objects.filter(title=title_ar, archived_at=None) if c.versions.exists()]
            if len(published) != 1:
                raise SystemExit(f"NEXT_VERSION needs exactly one published course titled {title_ar}, found {len(published)}")
            course = published[0]
        else:
            for old in Course.objects.filter(title=title_ar):
                if old.versions.exists():
                    raise SystemExit(f"{title_ar} has been published before; it is left as it is. "
                                     "Build with NEXT_VERSION=1 to prepare its next version as a draft")
                old.delete()
            course = services.create_course(owner, title_ar, purpose="", fallback="ar")
        cid = course.pk

        def run(op, payload):
            return services.apply(owner, cid, op, payload)

        if next_version:  # clear the draft through the Studio itself; deleted items stay restorable
            for old in Course.objects.get(pk=cid).modules.filter(deleted_at=None).order_by("position"):
                run("module.delete", {"id": str(old.pk)})

        def details_revision():
            return Course.objects.get(pk=cid).details_revision

        settings = {"languages": ["ar", "en"], "purpose": "", "minutes": program.get("minutes"),
                    "scored": program["pass_mark"] is not None, "pass_mark": program["pass_mark"], "cover": program["cover"],
                    "certificate": program["certificate"]}
        for code in ("ar", "en"):  # like the editor, every save carries the settings as well as the words
            run("course.update", {"revision": details_revision(), "language": code, "data": {
                **{k: program[k][code] for k in ("title", "summary", "goal", "audience")}, **settings}})
        counts = {"modules": 0, "lessons": 0, "blocks": 0, "questions": 0}
        for m in program["modules"]:
            mid = run("module.add", {"title": m["title"]["ar"], "language": "ar"})["focus"]["id"]
            run("module.update", {"id": mid, "revision": Module.objects.get(pk=mid).revision, "language": "en", "title": m["title"]["en"]})
            counts["modules"] += 1
            for les in m["lessons"]:
                lid = run("lesson.add", {"module": mid, "title": les["title"]["ar"], "language": "ar"})["focus"]["id"]
                run("lesson.update", {"id": lid, "revision": Lesson.objects.get(pk=lid).revision, "language": "en", "title": les["title"]["en"]})
                counts["lessons"] += 1
                for b in les["blocks"]:
                    bid = run("block.add", {"lesson": lid, "kind": b["kind"], "language": "ar"})["focus"]["id"]
                    for code in ("ar", "en"):
                        run("block.update", {"id": bid, "revision": Block.objects.get(pk=bid).revision, "language": code, "data": b[code]})
                    counts["blocks"] += 1
                    counts["questions"] += b["kind"] == "question"
        course.refresh_from_db()
        problems = services.review(course)
    return course, counts, problems


if os.environ.get("PROGRAM"):
    here = os.environ.get("PROGRAMS_DIR", "docs/academy/programs")
    namespace = dict(globals())
    exec(open(os.path.join(here, os.environ["PROGRAM"] + ".py"), encoding="utf-8").read(), namespace)
    course, counts, problems = build(namespace["PROGRAM"], os.environ["OWNER"], next_version=os.environ.get("NEXT_VERSION") == "1")
    print("built", course.pk, counts)
    print("review", problems)
