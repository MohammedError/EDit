"""Every change to a course goes through here, inside a transaction that holds the course row."""

import copy
import hashlib
import io
import json
import re
import uuid
import zipfile

from django.core.exceptions import ObjectDoesNotExist
from django.conf import settings
from django.db import transaction
from django.db.models import Max
from django.utils import timezone

from apps.core import audit

from . import audience, blocks, covers, language as lang
from .models import Asset, Block, Course, CourseVersion, DraftBackup, Lesson, LessonExperience, Module

MAX_MODULES, MAX_LESSONS, MAX_BLOCKS = 60, 300, 120
MAX_UPLOAD_BYTES = 10 * 1024 * 1024
IMAGE_MAX_SIDE = 2000


class CourseError(Exception):
    """A refusal the editor can explain. `code` is a key in strings.py (error_<code>)."""

    def __init__(self, code, status=400, **extra):
        super().__init__(code)
        self.code, self.status, self.extra = code, status, extra


# ---- Access -----------------------------------------------------------------------------------------------------

def can_author(user):
    return user.is_authenticated and user.is_active and user.has_perm("courses.author_course")


def editable_courses(user):
    if not can_author(user):
        return Course.objects.none()
    if user.has_perm("courses.manage_all_courses"):
        return Course.objects.all()
    return Course.objects.filter(owner=user)


def locked(user, course_id):
    course = editable_courses(user).select_for_update().filter(pk=course_id).first()
    if course is None:
        raise CourseError("not_found", 404)
    return course


def _writable(course):
    if course.archived_at:
        raise CourseError("archived", 409)


# ---- Reading the draft ------------------------------------------------------------------------------------------

def tree(course):
    """The live draft in order: [(module, [(lesson, [block, ...]), ...]), ...] in three queries."""
    lessons, rows = {}, {}
    for block in Block.objects.filter(
        lesson__module__course=course, deleted_at=None, lesson__deleted_at=None, lesson__module__deleted_at=None
    ).order_by("position"):
        rows.setdefault(block.lesson_id, []).append(block)
    for lesson in Lesson.objects.filter(
        module__course=course, deleted_at=None, module__deleted_at=None
    ).order_by("position"):
        lessons.setdefault(lesson.module_id, []).append((lesson, rows.get(lesson.pk, [])))
    return [(m, lessons.get(m.pk, [])) for m in course.modules.filter(deleted_at=None).order_by("position")]


def review(course, draft=None, assets=None):
    """Everything that stops the course from being published, in reading order, each with where to fix it."""
    draft = tree(course) if draft is None else draft
    if assets is None:
        assets = {str(pk): kind for pk, kind in course.assets.values_list("pk", "kind")}
    issues = []

    def add(code, kind, item=None, lesson=None):
        issues.append({"code": code, "at": kind, "id": str(item.pk) if item else None,
                       "lesson": str(lesson.pk) if lesson else None})

    if not course.title.strip():
        add("course_title", "course")
    if not course.goal.strip():
        add("course_goal", "course")
    questions = any(b.kind == "question" and b.data["required"] for _, ls in draft for _, bs in ls for b in bs)
    if questions and course.scored is None:
        add("scoring", "course")  # the author has not said whether the questions decide a result
    elif questions and course.scored and course.pass_mark is None:
        add("pass_mark", "course")
    if not any(lessons for _, lessons in draft):
        add("no_lessons", "outline")
    need_sources = getattr(settings, "COURSE_REQUIRE_SOURCES", True)
    for module, lessons in draft:
        if len(draft) > 1:
            if not module.title.strip():
                add("module_title", "module", module)
            if not lessons and any(ls for _, ls in draft):
                add("module_empty", "module", module)
        for lesson, rows in lessons:
            if not lesson.title.strip():
                add("lesson_title", "lesson", lesson, lesson)
            if not any(b.kind != "divider" for b in rows):
                add("lesson_empty", "lesson", lesson, lesson)
            for block in rows:
                for code in blocks.problems(block.kind, block.data, assets):
                    add(code, "block", block, lesson)
                # a cue must be found in the situation of every language it is written in, or it paints nothing
                if block.kind == "question" and not blocks.cue_missing(block.data) and any(
                        blocks.cue_missing(lang.view(block.kind, block.data, words)) for words in (block.texts or {}).values()):
                    add("question_cue", "block", block, lesson)
            if need_sources and rows and not any(b.kind == "sources" and any(i["title"].strip() for i in b.data["items"])
                                                 for b in rows):
                add("lesson_no_source", "lesson", lesson, lesson)
    if getattr(settings, "COURSE_REQUIRE_REVIEW", True) and not issues and not review_confirmed(course, draft):
        add("review_unconfirmed", "course")
    return issues


def estimated_minutes(draft):
    """An unhurried reading pace (180 words a minute) plus half a minute for each activity. Only an estimate: the author
    may set the real duration, and the learner is told it is approximate when it was not set."""
    import re

    words = activities = 0
    for _, lessons in draft:
        for _, rows in lessons:
            for block in rows:
                if block.kind in blocks.ACTIVITY_KINDS:
                    activities += 1
                text = re.sub(r"<[^>]+>", " ", json.dumps(block.data, ensure_ascii=False))
                words += sum(1 for w in re.split(r"[\s\"{}\[\],:]+", text) if any(ch.isalpha() for ch in w))
    return max(1, round(words / 180 + activities / 2)) if (words or activities) else None


def notes(course, draft=None):
    """What does not stop publishing but deserves a look, each with its level, reason and place:
    "quality" is worth fixing before publishing, "suggestion" is optional. Never content: only facts about the draft."""
    draft = tree(course) if draft is None else draft
    found = []

    def add(level, code, kind, item=None, lesson=None):
        found.append({"level": level, "code": code, "at": kind, "id": str(item.pk) if item else None,
                      "lesson": str(lesson.pk) if lesson else None})

    rows_all = [(lesson, rows) for _, lessons in draft for lesson, rows in lessons]
    if rows_all and not course.summary.strip():
        add("quality", "note_summary", "course")
    if rows_all and not any(b.kind in blocks.ACTIVITY_KINDS for _, rows in rows_all for b in rows):
        add("quality", "note_no_activity", "course")
    for lesson, rows in rows_all:
        for block in rows:
            if block.kind == "sources":
                items = [i for i in block.data["items"] if i["title"].strip()]
                if any(not i["url"] for i in items):
                    add("quality", "note_source_link", "block", block, lesson)
                elif items and any(not i["date"].strip() for i in items):
                    add("suggestion", "note_source_date", "block", block, lesson)
            if block.kind == "question" and block.data["required"] and not block.data["explanation"].strip() \
                    and not any(o.get("feedback", "").strip() for o in block.data["options"]):
                add("quality", "note_question_why", "block", block, lesson)
        words = sum(len(re.sub(r"<[^>]+>", " ", b.data.get("html", "")).split()) for b in rows if b.kind == "text")
        if words > 1200:
            add("suggestion", "note_lesson_long", "lesson", lesson, lesson)
    if rows_all and not course.audience.strip():
        add("suggestion", "note_audience", "course")
    return found


REVIEW_CHECKS = ("goal_clear", "fits_audience", "facts_sourced", "language_checked", "assessment_clear", "looks_right")


def _confirmed_now(course, draft):
    """The checks ticked so far, as long as they were ticked for the draft exactly as it is now."""
    found = course.checks or {}
    if found.get("digest") != digest(snapshot(course, draft)):
        return []
    return [k for k in found.get("keys") or [] if k in REVIEW_CHECKS]


def review_confirmed(course, draft=None):
    """Whether the author confirmed every review check for the draft exactly as it is now."""
    found = course.checks or {}
    return (set(found.get("keys") or []) >= set(REVIEW_CHECKS)
            and found.get("digest") == digest(snapshot(course, tree(course) if draft is None else draft)))


# The five steps of making a course, in order (docs/academy/studio/five-steps.md). The editor draws the same rule
# (static/studio/js/journey.js). Arranging the outline, the sources, the preview and sharing are parts of their step.
STEPS = ("about", "content", "assess", "review", "publish")
STRUCTURE_CODES = {"no_lessons", "module_title", "module_empty", "lesson_title"}


def stage_of(issue):
    code = issue["code"]
    if code in ("course_title", "course_goal"):
        return "about"
    if code in ("scoring", "pass_mark"):
        return "assess"
    if code in ("lesson_no_source", "review_unconfirmed"):
        return "review"
    return "content"  # the outline and every lesson


def steps_done(draft, issues, published, changed, shared=False):
    """Which steps are done. A step counts as done when nothing in it, or before it, stops publishing. Sharing is
    optional, inside the last step, so `shared` no longer decides anything (kept for callers)."""
    has_lessons = any(rows for _, rows in draft)
    left = {name: [i for i in issues if stage_of(i) == name] for name in STEPS}
    done = {}
    for name in STEPS:
        if name == "about":
            done[name] = not left[name]
        elif name == "publish":
            done[name] = published and not changed and not issues
        elif name == "content":
            done[name] = has_lessons and not left[name]
        else:
            done[name] = has_lessons and not left[name] and done[STEPS[STEPS.index(name) - 1]]
    return done


def lesson_states(draft, issues):
    """empty: nothing in it yet. partial: something is missing. ready: could be published as it is."""
    flagged = {i["lesson"] for i in issues if i["lesson"]}
    return {
        str(lesson.pk): "empty" if not rows else "partial" if str(lesson.pk) in flagged else "ready"
        for _, lessons in draft for lesson, rows in lessons
    }


def _other(item, offered):
    """An item's words in the course's other languages, for the snapshot ({} when there are none)."""
    return {code: words for code, words in (item.texts or {}).items() if code in offered[1:] and words}


def snapshot(course, draft=None):
    """What publishing stores. Keys that only multilingual or purposeful courses have are added only then, so the
    digest of a course that uses neither stays what it was before languages existed."""
    draft = tree(course) if draft is None else draft
    offered = course.offered

    def item(row, **fields):
        found = {"id": str(row.pk), **fields}
        words = _other(row, offered)
        if words:
            found["texts"] = words
        return found

    snap = {
        "schema": 1,
        "course": {
            "id": str(course.pk), "title": course.title, "summary": course.summary, "goal": course.goal, "audience": course.audience,
            "language": course.language, "minutes": course.minutes or estimated_minutes(draft),
            "minutes_estimated": course.minutes is None, "pass_mark": course.pass_mark if course.scored is not False else None,
            "cover": covers.known(course.cover) or covers.default_for(course.pk), "certificate": course.certificate,
        },
        "modules": [
            item(m, title=m.title, lessons=[
                item(x, title=x.title, blocks=[item(b, kind=b.kind, data=b.data) for b in rows])
                for x, rows in lessons])
            for m, lessons in draft if lessons
        ],
    }
    if course.purpose:
        snap["course"]["purpose"] = course.purpose
    if len(offered) > 1:
        coverage = lang.coverage(course, draft)
        snap["languages"] = offered
        snap["ready"] = [code for code in offered if coverage[code]["percent"] == 100]
        words = {code: {f: (course.texts or {}).get(code, {}).get(f, "") for f in lang.COURSE_WORDS} for code in offered[1:]}
        snap["course"]["texts"] = words
    return snap


def digest(snap):
    return hashlib.sha256(json.dumps(snap, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def editing(course, code):
    """The language an edit is made in: one the course is offered in, else its first."""
    return code if code in course.offered else course.language


def _seen_title(item, code, first):
    return item.title if code == first else (item.texts or {}).get(code, {}).get("title", "")


def intended_state(course):
    """The audience the author has in mind, in numbers only: an author sees no names."""
    rule = audience.clean(course.intended)
    if audience.is_empty(rule):
        return {"rule": rule, "total": None}
    found = audience.breakdown(audience.matching(rule))
    return {"rule": rule, **found}


def state(course, user, code=None):
    """What the editor needs to draw itself, seen through one of the course's languages."""
    from .learning import opening_state

    first, code = course.language, editing(course, code)
    draft = tree(course)
    assets = list(course.assets.defer("content"))
    issues = review(course, draft, {str(a.pk): a.kind for a in assets})
    states = lesson_states(draft, issues)
    versions = list(course.versions.defer("snapshot").select_related("published_by"))
    coverage = lang.coverage(course, draft)
    words = course.texts.get(code, {}) if code != first else {f: getattr(course, f) for f in lang.COURSE_WORDS}
    missing = {(p["at"], p["id"]) for p in coverage.get(code, {}).get("places", [])}

    def block(b):
        found = {"id": str(b.pk), "kind": b.kind, "revision": b.revision,
                 "data": b.data if code == first else lang.view(b.kind, b.data, (b.texts or {}).get(code, {}))}
        if code != first:  # what the first language says here, for whoever is writing this one
            found["source"] = lang.plain_words(b.kind, b.data)
            found["untranslated"] = ("block", str(b.pk)) in missing
        return found

    return {
        "course": {
            "id": str(course.pk), **{f: words.get(f, "") or "" for f in lang.COURSE_WORDS},
            "language": first, "editing": code, "languages": course.offered, "purpose": course.purpose,
            "minutes": course.minutes, "pass_mark": course.pass_mark, "scored": course.scored,
            "cover": covers.known(course.cover) or covers.default_for(course.pk), "certificate": course.certificate,
            "details_revision": course.details_revision, "revision": course.revision,
            "archived": course.archived_at is not None, "can_publish": user.has_perm("courses.publish_course"),
            "can_assign": user.has_perm("courses.assign_course"),
            "source": {f: getattr(course, f) for f in lang.COURSE_WORDS} if code != first else None,
        },
        "coverage": {c: {k: v for k, v in found.items() if k != "places"} for c, found in coverage.items()},
        "gaps": [p for p in coverage.get(code, {}).get("places", [])],
        "intended": intended_state(course),
        "modules": [
            {"id": str(m.pk), "title": _seen_title(m, code, first), "revision": m.revision,
             "source": m.title if code != first else None, "lessons": [
                {"id": str(x.pk), "title": _seen_title(x, code, first), "revision": x.revision, "state": states[str(x.pk)],
                 "source": x.title if code != first else None,
                 "untranslated": code != first and any(p["lesson"] == str(x.pk) for p in coverage[code]["places"]),
                 "blocks": [block(b) for b in rows]}
                for x, rows in lessons]}
            for m, lessons in draft
        ],
        "assets": {str(a.pk): asset_info(a) for a in assets},
        "issues": issues,
        "notes": notes(course, draft),
        "estimate": estimated_minutes(draft),
        "review": {"checks": list(REVIEW_CHECKS),
                   "confirmed": _confirmed_now(course, draft),
                   "required": getattr(settings, "COURSE_REQUIRE_REVIEW", True)},
        "versions": [
            {"number": v.number, "at": v.published_at.isoformat(), "by": v.published_by.get_full_name(), "note": v.note}
            for v in versions
        ],
        "changed": not versions or versions[0].digest != digest(snapshot(course, draft)),
        "opening": opening_state(course),
        "experiences": _experiences_state(course, draft, versions),
        "backup": _backup_info(course),
        "saved_at": course.updated_at.isoformat(),
    }


def _experiences_state(course, draft, versions):
    from . import experiences

    shapes = _experience_shapes(draft)
    published = set()
    if versions:
        from .learning import lessons_of

        latest = CourseVersion.objects.only("snapshot").get(pk=versions[0].pk)
        published = {x["id"] for x in lessons_of(latest.snapshot)}
    return experiences.studio_state(shapes, course.offered, published)


def _backup_info(course):
    last = course.backups.defer("snapshot").first()
    return {"at": last.created_at.isoformat(), "number": last.replaced_with} if last else None


def asset_info(asset):
    return {"id": str(asset.pk), "kind": asset.kind, "name": asset.name, "size": asset.size, "width": asset.width,
            "height": asset.height}


# ---- Changing the draft -----------------------------------------------------------------------------------------

def _touch(course, user, *fields):
    course.revision += 1
    course.updated_at = timezone.now()
    course.updated_by = user
    course.save(update_fields=["revision", "updated_at", "updated_by", *fields])


# Where each kind of training starts: empty modules and lessons holding empty elements of the right kinds, for the
# author to name and write. Nothing in them says anything; an empty title shows as "untitled" until it is written.
STARTERS = {
    "procedure": [[["text"], ["steps"], ["checklist"]]],
    "policy": [[["text"], ["acknowledgment"]]],
    "practice": [[["text", "question"], ["text", "question"]]],
    "onboarding": [[["text"]], [["text"]], [["checklist"]]],
    "knowledge": [[["text"]], [["question", "question", "question"]]],
}
# Whether required questions decide a result, when the purpose says so plainly. The author can change it.
SCORED = {"policy": False, "practice": False, "knowledge": True, "procedure": False}


def written_in(text, fallback):
    """The language a title was typed in, from its letters: nobody is asked which language they are writing in."""
    arabic = sum(1 for ch in text if "\u0600" <= ch <= "\u06ff")
    latin = sum(1 for ch in text if ch.isascii() and ch.isalpha())
    if arabic > latin:
        return Course.Language.ARABIC
    if latin > arabic:
        return Course.Language.ENGLISH
    return fallback if fallback in Course.Language.values else Course.Language.ARABIC


@transaction.atomic
def create_course(user, title, purpose="", request=None, fallback="ar"):
    title = " ".join((title or "").split())[:200]
    if not title:
        raise CourseError("title_required")
    purpose = purpose if purpose in Course.Purpose.values else ""
    first = written_in(title, fallback)
    course = Course.objects.create(owner=user, title=title, language=first, languages=[first], purpose=purpose,
                                   scored=SCORED.get(purpose), updated_by=user)
    plan = STARTERS.get(purpose)
    if not plan:
        Module.objects.create(course=course)  # unnamed: invisible to the author until there is a second one
    for m, lessons in enumerate(plan or []):
        module = Module.objects.create(course=course, position=m)
        for n, kinds in enumerate(lessons):
            lesson = Lesson.objects.create(module=module, position=n)
            Block.objects.bulk_create(Block(lesson=lesson, kind=k, data=blocks.default_data(k, first), position=p)
                                      for p, k in enumerate(kinds))
    audit.record("course.created", request=request, actor=user, target=course, details={"purpose": purpose, "language": first})
    return course


def _uuid(value):
    try:
        return uuid.UUID(str(value))
    except ValueError:
        raise CourseError("not_found", 404) from None


def _find(course, kind, item_id, deleted=False):
    qs = {
        "module": Module.objects.filter(course=course),
        "lesson": Lesson.objects.filter(module__course=course).select_related("module"),
        "block": Block.objects.filter(lesson__module__course=course).select_related("lesson__module"),
    }[kind]
    if not deleted:
        qs = qs.filter(deleted_at=None)
        if kind == "lesson":
            qs = qs.filter(module__deleted_at=None)
        if kind == "block":
            qs = qs.filter(lesson__deleted_at=None, lesson__module__deleted_at=None)
    try:
        return qs.get(pk=_uuid(item_id))
    except ObjectDoesNotExist:
        raise CourseError("not_found", 404) from None


def _siblings(item):
    qs = {Module: lambda: Module.objects.filter(course=item.course_id),
          Lesson: lambda: Lesson.objects.filter(module=item.module_id),
          Block: lambda: Block.objects.filter(lesson=item.lesson_id)}[type(item)]()
    return qs.filter(deleted_at=None).order_by("position")


def _place(item, index):
    """Put a saved item at `index` among its siblings (None: last) and renumber them."""
    rows = [x for x in _siblings(item) if x.pk != item.pk]
    if not isinstance(index, int) or isinstance(index, bool):
        index = len(rows)
    rows.insert(max(0, min(index, len(rows))), item)
    changed = []
    for position, row in enumerate(rows):
        if row.position != position:
            row.position = position
            changed.append(row)
    type(item).objects.bulk_update(changed, ["position"])


def _check_revision(item, payload, field="revision"):
    if payload.get("revision") != getattr(item, field):
        raise CourseError("conflict", 409)


def _title(payload):
    value = payload.get("title")
    return " ".join(value.split())[:200] if isinstance(value, str) else ""


def _words(data):
    return {"title": _title(data), "summary": str(data.get("summary") or "").replace("\x00", "")[:600],
            "goal": str(data.get("goal") or "").replace("\x00", "")[:1000],
            "audience": str(data.get("audience") or "").replace("\x00", "")[:300]}


def op_course_update(course, user, payload):
    _check_revision(course, payload, "details_revision")
    data = payload.get("data") if isinstance(payload.get("data"), dict) else {}
    code = editing(course, payload.get("language"))
    words = _words(data)
    if code == course.language:
        if not words["title"]:
            raise CourseError("title_required")
        for name, value in words.items():
            setattr(course, name, value)
    else:
        course.texts = {**(course.texts or {}), code: words}
    wanted = data.get("languages")
    if isinstance(wanted, list):
        course.languages = [course.language, *dict.fromkeys(x for x in wanted if x in Course.Language.values and x != course.language)]
    if data.get("purpose") in ("", *Course.Purpose.values):
        course.purpose = data["purpose"]
    if "intended" in data:
        course.intended = audience.clean(data["intended"])
    if data.get("scored") in (True, False, None) and "scored" in data:
        course.scored = data["scored"]
        if course.scored is False:
            data["pass_mark"] = None  # practice questions have no pass mark
    for name, high in (("minutes", 6000), ("pass_mark", 100)):
        value = data.get(name)
        if value is not None and (isinstance(value, bool) or not isinstance(value, int) or not 1 <= value <= high):
            raise CourseError(f"{name}_range")
        setattr(course, name, value)
    if course.pass_mark is not None and "scored" not in data:
        course.scored = True  # choosing a pass mark is choosing to score
    if data.get("cover") in covers.ARTS:
        course.cover = data["cover"]
    if isinstance(data.get("certificate"), bool):
        course.certificate = data["certificate"]
    course.details_revision += 1
    _touch(course, user, "title", "summary", "goal", "audience", "texts", "languages", "purpose", "intended", "scored",
           "minutes", "pass_mark", "cover", "certificate", "details_revision")
    return {"revision": course.details_revision}


def op_review_confirm(course, user, payload):
    """The author ticks the review checks. Stored with the draft's fingerprint, so a later change asks for them again."""
    keys = [k for k in (payload.get("keys") or []) if k in REVIEW_CHECKS]
    course.checks = {"keys": list(dict.fromkeys(keys)), "digest": digest(snapshot(course)) if keys else ""}
    course.save(update_fields=["checks"])
    audit.record("course.review_confirmed", actor=user, target=course, details={"keys": course.checks["keys"]})
    return {"checks": course.checks["keys"]}


def op_module_add(course, user, payload):
    live = list(course.modules.filter(deleted_at=None).order_by("position"))
    if len(live) >= MAX_MODULES:
        raise CourseError("too_many")
    # The unnamed first module with nothing in it simply becomes the module being added.
    if len(live) == 1 and not live[0].title and not live[0].lessons.filter(deleted_at=None).exists():
        module = live[0]
        module.title = _title(payload)
        module.revision += 1
        module.save(update_fields=["title", "revision"])
    else:
        module = Module.objects.create(course=course, title=_title(payload), position=len(live))
    _touch(course, user)
    return {"focus": {"at": "module", "id": str(module.pk)}}


def op_outline_import(course, user, payload):
    """A plan pasted as text, already split by the editor and confirmed by the author: [{title, lessons: [title]}].
    It is added after what exists; nothing is replaced. A first group without a title joins the last module."""
    plan = payload.get("modules")
    if not isinstance(plan, list) or not all(isinstance(m, dict) and isinstance(m.get("lessons"), list) for m in plan):
        raise CourseError("plan_empty")
    plan = [(_title(m), [x for x in (_title({"title": v}) for v in m["lessons"]) if x]) for m in plan]
    plan = [(title, lessons) for title, lessons in plan if title or lessons]
    if not plan:
        raise CourseError("plan_empty")
    live = list(course.modules.filter(deleted_at=None).order_by("position"))
    have = Lesson.objects.filter(module__course=course, deleted_at=None).count()
    if len(live) + len(plan) > MAX_MODULES or have + sum(len(x) for _, x in plan) > MAX_LESSONS:
        raise CourseError("too_many")
    first = None
    for n, (title, lessons) in enumerate(plan):
        last = live[-1]
        free = not last.title and not last.lessons.filter(deleted_at=None).exists()
        if n == 0 and not title:
            module = last
        elif free:
            module = last
            module.title, module.revision = title, module.revision + 1
            module.save(update_fields=["title", "revision"])
        else:
            module = Module.objects.create(course=course, title=title, position=last.position + 1)
            live.append(module)
        start = module.lessons.filter(deleted_at=None).count()
        made = [Lesson(module=module, title=name, position=start + k) for k, name in enumerate(lessons)]
        Lesson.objects.bulk_create(made)
        first = first or (made[0] if made else None)
    _touch(course, user)
    return {"focus": {"at": "lesson", "id": str(first.pk)}} if first else {}


def op_lesson_add(course, user, payload):
    if Lesson.objects.filter(module__course=course, deleted_at=None).count() >= MAX_LESSONS:
        raise CourseError("too_many")
    if payload.get("module"):
        module = _find(course, "module", payload["module"])
    else:
        module = course.modules.filter(deleted_at=None).order_by("-position").first() or Module.objects.create(course=course)
    lesson = Lesson.objects.create(module=module, title=_title(payload))
    _place(lesson, payload.get("index"))
    _touch(course, user)
    return {"focus": {"at": "lesson", "id": str(lesson.pk)}}


def op_block_add(course, user, payload):
    lesson = _find(course, "lesson", payload.get("lesson"))
    kind = payload.get("kind")
    if kind not in blocks.KINDS:
        raise CourseError("not_found", 404)
    if lesson.blocks.filter(deleted_at=None).count() >= MAX_BLOCKS:
        raise CourseError("too_many")
    block = Block.objects.create(lesson=lesson, kind=kind, data=blocks.default_data(kind, course.language))
    _place(block, payload.get("index"))
    if payload.get("replace"):  # typing "/" in an empty text: the new element takes its place
        empty = _find(course, "block", payload["replace"])
        if empty.lesson_id == lesson.pk and empty.kind == "text" and not empty.data.get("html"):
            empty.delete()
            _place(block, block.position)
    _touch(course, user)
    return {"focus": {"at": "block", "id": str(block.pk), "lesson": str(lesson.pk)}}


def _rename(kind):
    def op(course, user, payload):
        item = _find(course, kind, payload.get("id"))
        _check_revision(item, payload)
        code = editing(course, payload.get("language"))
        if code == course.language:
            item.title = _title(payload)
        else:
            item.texts = {**(item.texts or {}), code: {**(item.texts or {}).get(code, {}), "title": _title(payload)}}
        item.revision += 1
        item.save(update_fields=["title", "texts", "revision"])
        _touch(course, user)
        return {"revision": item.revision}
    return op


def op_block_update(course, user, payload):
    block = _find(course, "block", payload.get("id"))
    _check_revision(block, payload)
    data = blocks.clean_data(block.kind, payload.get("data"))
    if data.get("asset") and not course.assets.filter(pk=data["asset"]).exists():
        data["asset"] = None
    code = editing(course, payload.get("language"))
    if code == course.language:
        block.data = data
    else:  # the structure is shared; the words written here belong to this language only
        block.data = lang.restructure(block.kind, data, block.data)
        block.texts = {**(block.texts or {}), code: lang.words_of(block.kind, data)}
    block.revision += 1
    block.save(update_fields=["data", "texts", "revision"])
    _touch(course, user)
    return {"revision": block.revision, "data": data}


def _move(kind):
    def op(course, user, payload):
        item = _find(course, kind, payload.get("id"))
        source = None
        if kind == "lesson" and payload.get("module"):
            target = _find(course, "module", payload["module"])
            if target.pk != item.module_id:
                source, item.module = item.module, target
        elif kind == "block" and payload.get("lesson"):
            target = _find(course, "lesson", payload["lesson"])
            if target.pk != item.lesson_id:
                source, item.lesson = item.lesson, target
        if source is not None:
            item.save(update_fields=["module" if kind == "lesson" else "lesson"])
        _place(item, payload.get("index"))
        _touch(course, user)
        return {"focus": {"at": kind, "id": str(item.pk), "lesson": str(item.lesson_id) if kind == "block" else None}}
    return op


def _delete(kind):
    def op(course, user, payload):
        item = _find(course, kind, payload.get("id"))
        item.deleted_at = timezone.now()
        item.save(update_fields=["deleted_at"])
        if kind == "module" and not course.modules.filter(deleted_at=None).exists():
            Module.objects.create(course=course)
        _touch(course, user)
        return {"deleted": {"at": kind, "id": str(item.pk)}}
    return op


def _restore(kind):
    def op(course, user, payload):
        item = _find(course, kind, payload.get("id"), deleted=True)
        parent = {"module": None, "lesson": getattr(item, "module", None), "block": getattr(item, "lesson", None)}[kind]
        if parent is not None and (parent.deleted_at or (kind == "block" and parent.module.deleted_at)):
            raise CourseError("parent_deleted", 409)
        if item.deleted_at:
            index, item.deleted_at = item.position, None
            item.save(update_fields=["deleted_at"])
            if kind == "module":  # drop the empty placeholder created when the last module was deleted
                course.modules.filter(deleted_at=None, title="", lessons=None).exclude(pk=item.pk).delete()
            _place(item, index)
            _touch(course, user)
        return {"focus": {"at": kind, "id": str(item.pk), "lesson": str(item.lesson_id) if kind == "block" else None}}
    return op


def _copy_block(block, lesson, position):
    return Block(lesson=lesson, kind=block.kind, data=copy.deepcopy(block.data), texts=copy.deepcopy(block.texts), position=position)


def op_lesson_duplicate(course, user, payload):
    lesson = _find(course, "lesson", payload.get("id"))
    if Lesson.objects.filter(module__course=course, deleted_at=None).count() >= MAX_LESSONS:
        raise CourseError("too_many")
    twin = Lesson.objects.create(module=lesson.module, title=lesson.title, texts=copy.deepcopy(lesson.texts))
    Block.objects.bulk_create(
        _copy_block(b, twin, n) for n, b in enumerate(lesson.blocks.filter(deleted_at=None).order_by("position"))
    )
    _place(twin, lesson.position + 1)
    _touch(course, user)
    return {"focus": {"at": "lesson", "id": str(twin.pk)}}


def op_module_duplicate(course, user, payload):
    module = _find(course, "module", payload.get("id"))
    lessons = list(module.lessons.filter(deleted_at=None).order_by("position").prefetch_related("blocks"))
    if (course.modules.filter(deleted_at=None).count() >= MAX_MODULES
            or Lesson.objects.filter(module__course=course, deleted_at=None).count() + len(lessons) > MAX_LESSONS):
        raise CourseError("too_many")
    twin = Module.objects.create(course=course, title=module.title, texts=copy.deepcopy(module.texts))
    for number, lesson in enumerate(lessons):
        copied = Lesson.objects.create(module=twin, title=lesson.title, texts=copy.deepcopy(lesson.texts), position=number)
        Block.objects.bulk_create(_copy_block(b, copied, n) for n, b in enumerate(
            sorted((b for b in lesson.blocks.all() if b.deleted_at is None), key=lambda b: b.position)))
    _place(twin, module.position + 1)
    _touch(course, user)
    return {"focus": {"at": "module", "id": str(twin.pk)}}


def op_block_duplicate(course, user, payload):
    block = _find(course, "block", payload.get("id"))
    if block.lesson.blocks.filter(deleted_at=None).count() >= MAX_BLOCKS:
        raise CourseError("too_many")
    twin = _copy_block(block, block.lesson, block.position)
    twin.save()
    _place(twin, block.position + 1)
    _touch(course, user)
    return {"focus": {"at": "block", "id": str(twin.pk), "lesson": str(block.lesson_id)}}


# ---- Designed experiences (apps/courses/experiences.py) -------------------------------------------------------------

def _experience_lesson(course, lesson_id):
    lesson = Lesson.objects.filter(pk=lesson_id, module__course=course, deleted_at=None, module__deleted_at=None).first() \
        if isinstance(lesson_id, str) and re.fullmatch(r"[0-9a-f-]{36}", lesson_id) else None
    if lesson is None:
        raise CourseError("not_found", 404)
    return lesson


def _experience_shape(lesson):
    rows = Block.objects.filter(lesson=lesson, deleted_at=None).order_by("position")
    return {"id": str(lesson.pk), "blocks": [{"id": str(b.pk), "kind": b.kind, "data": b.data, "texts": b.texts or {}} for b in rows]}


def _experience_shapes(draft):
    """Every lesson of the draft as the experience checks read it, with each block's words in every language."""
    return [{"id": str(x.pk), "blocks": [{"id": str(b.pk), "kind": b.kind, "data": b.data, "texts": b.texts or {}} for b in rows]}
            for _m, lessons in draft for x, rows in lessons]


def _clean_parts(raw, languages):
    """Only what each part type is made of: known fields, keys as short strings, the real party's words per offered
    language. Whether it fits the lesson is checked separately (experiences.problems)."""
    from . import experiences

    key = lambda v: v if isinstance(v, str) and re.fullmatch(r"[0-9A-Za-z-]{1,36}", v) else ""  # noqa: E731
    clean = []
    for part in (raw if isinstance(raw, list) else [])[:experiences.MAX_PARTS]:
        kind = part.get("type") if isinstance(part, dict) else None
        if kind not in experiences.TYPES:
            continue
        made = {"type": kind}
        if kind in ("decisions", "compare"):
            made["blocks"] = [key(k) for k in (part.get("blocks") if isinstance(part.get("blocks"), list) else [])][:40]
        else:
            made["block"] = key(part.get("block"))
        if kind == "card":
            made["earlier"] = [key(k) for k in (part.get("earlier") if isinstance(part.get("earlier"), list) else [])][:experiences.MAX_EARLIER]
        if kind == "rewrite":
            line = part.get("line")
            made["line"] = line if isinstance(line, int) and not isinstance(line, bool) and 0 <= line < 40 else 0
        if kind == "channel":
            routes = part.get("routes") if isinstance(part.get("routes"), dict) else {}
            made["routes"] = {key(k): v for k, v in routes.items() if key(k) and v in experiences.ROUTES}
        if kind in experiences.CHANNEL_TYPES:
            real = part.get("real") if isinstance(part.get("real"), dict) else {}
            made["real"] = {code: " ".join(str(real.get(code) or "").split())[:60] for code in languages}
        clean.append(made)
    return clean


def op_experience_save(course, user, payload):
    lesson = _experience_lesson(course, payload.get("lesson"))
    from . import experiences

    row, _ = LessonExperience.objects.get_or_create(lesson_id=str(lesson.pk), defaults={"config": {"parts": []}})
    # Parts of retired types are never shown or edited, and never lost: they ride along after the parts the author sees.
    row.draft = {"parts": _clean_parts(payload.get("parts"), course.offered) + experiences.retired_parts(row.draft)}
    row.save(update_fields=["draft", "updated_at"])
    _touch(course, user)
    return {"focus": {"at": "lesson", "id": str(lesson.pk)}}


def op_experience_publish(course, user, payload):
    """The draft becomes what employees see, by whoever may publish courses, and only when nothing is wrong with it."""
    from . import experiences

    if not user.has_perm("courses.publish_course"):
        raise CourseError("publish_denied", 403)
    lesson = _experience_lesson(course, payload.get("lesson"))
    row = LessonExperience.objects.filter(lesson_id=str(lesson.pk)).first()
    if row is None:
        raise CourseError("not_found", 404)
    parts = experiences.parts_of(row.draft)
    every = experiences.course_blocks(_experience_shapes(tree(course)))
    if experiences.problems(parts, _experience_shape(lesson), course.offered, every):
        raise CourseError("experience_problems", 409)
    row.config, row.kind = {"parts": parts + experiences.retired_parts(row.config)}, LessonExperience.Kind.DESIGNED
    row.published_at, row.published_by = timezone.now(), user
    row.save(update_fields=["config", "kind", "published_at", "published_by", "updated_at"])
    audit.record("experience.published", actor=user, target=course,
                 details={"lesson": str(lesson.pk), "parts": [p["type"] for p in parts]})
    return {"focus": {"at": "lesson", "id": str(lesson.pk)}}


def op_experience_discard(course, user, payload):
    lesson = _experience_lesson(course, payload.get("lesson"))
    row = LessonExperience.objects.filter(lesson_id=str(lesson.pk)).first()
    if row is not None:
        row.draft = {"parts": [dict(p) for p in (row.config or {}).get("parts", [])]}
        row.save(update_fields=["draft", "updated_at"])
    return {"focus": {"at": "lesson", "id": str(lesson.pk)}}


OPS = {
    "course.update": op_course_update,
    "review.confirm": op_review_confirm,
    "module.add": op_module_add, "module.update": _rename("module"), "module.move": _move("module"),
    "outline.import": op_outline_import,
    "module.delete": _delete("module"), "module.restore": _restore("module"), "module.duplicate": op_module_duplicate,
    "lesson.add": op_lesson_add, "lesson.update": _rename("lesson"), "lesson.move": _move("lesson"),
    "lesson.delete": _delete("lesson"), "lesson.restore": _restore("lesson"), "lesson.duplicate": op_lesson_duplicate,
    "block.add": op_block_add, "block.update": op_block_update, "block.move": _move("block"),
    "block.delete": _delete("block"), "block.restore": _restore("block"), "block.duplicate": op_block_duplicate,
    "experience.save": op_experience_save, "experience.publish": op_experience_publish, "experience.discard": op_experience_discard,
}


@transaction.atomic
def apply(user, course_id, op, payload):
    if op not in OPS:
        raise CourseError("not_found", 404)
    course = locked(user, course_id)
    _writable(course)
    result = OPS[op](course, user, payload)
    return {**result, "state": state(course, user, payload.get("language"))}


# ---- Getting work back -------------------------------------------------------------------------------------------

def trash(course, limit=30):
    """What was deleted and can still be put back where it was, newest first."""
    gone = []
    for kind, rows in (
        ("module", course.modules.exclude(deleted_at=None)),
        ("lesson", Lesson.objects.filter(module__course=course, module__deleted_at=None).exclude(deleted_at=None)),
        ("block", Block.objects.filter(lesson__module__course=course, lesson__module__deleted_at=None, lesson__deleted_at=None)
            .exclude(deleted_at=None).select_related("lesson")),
    ):
        for row in rows.order_by("-deleted_at")[:limit]:
            entry = {"at": kind, "id": str(row.pk), "when": row.deleted_at.isoformat()}
            if kind == "block":
                entry.update(kind=row.kind, lesson=row.lesson.title, text=blocks.excerpt(row.kind, row.data))
            else:
                entry["title"] = row.title
            gone.append(entry)
    return sorted(gone, key=lambda e: e["when"], reverse=True)[:limit]


def _load(course, user, snap):
    """Make the draft equal to a snapshot of this same course. Rows keep their ids, so learners' progress still matches."""
    now, data = timezone.now(), snap["course"]
    for rows in (Block.objects.filter(lesson__module__course=course), Lesson.objects.filter(module__course=course), course.modules.all()):
        rows.filter(deleted_at=None).update(deleted_at=now)

    def put(model, pk, **fields):
        row = model.objects.filter(pk=pk).first() or model(pk=pk)
        for name, value in fields.items():
            setattr(row, name, value)
        row.deleted_at, row.revision = None, row.revision + 1
        row.save()
        return row

    for m, module_data in enumerate(snap["modules"]):
        module = put(Module, module_data["id"], course=course, title=module_data["title"], texts=module_data.get("texts", {}), position=m)
        for n, lesson_data in enumerate(module_data["lessons"]):
            lesson = put(Lesson, lesson_data["id"], module=module, title=lesson_data["title"], texts=lesson_data.get("texts", {}), position=n)
            for p, block in enumerate(lesson_data["blocks"]):
                put(Block, block["id"], lesson=lesson, kind=block["kind"], data=block["data"], texts=block.get("texts", {}), position=p)
    if not snap["modules"]:
        Module.objects.create(course=course)
    for name in ("title", "goal", "audience", "language", "minutes", "pass_mark"):
        setattr(course, name, data[name])
    if data.get("minutes_estimated"):  # the version showed an estimate, not a duration the author set
        course.minutes = None
    course.summary = data.get("summary", "")  # versions from before the field existed have none
    course.cover, course.certificate = data.get("cover", course.cover), data.get("certificate", course.certificate)
    course.languages = snap.get("languages", [course.language])
    course.texts = data.get("texts", {})
    course.purpose = data.get("purpose", course.purpose)
    course.scored = True if course.pass_mark is not None else (course.scored if course.scored is False else None)
    course.details_revision += 1
    _touch(course, user, "title", "summary", "goal", "audience", "language", "languages", "texts", "purpose", "scored",
           "minutes", "pass_mark", "cover", "certificate", "details_revision")


@transaction.atomic
def restore_version(user, course_id, number, request=None):
    """Replace the draft with a published version. The draft it replaces is kept first, so this can be undone."""
    course = locked(user, course_id)
    _writable(course)
    version = course.versions.filter(number=number if type(number) is int else 0).first()
    if version is None:
        raise CourseError("not_found", 404)
    before = snapshot(course)
    if digest(before) != version.digest:
        DraftBackup.objects.create(course=course, snapshot=before, replaced_with=version.number, created_by=user)
        _load(course, user, version.snapshot)
        audit.record("course.version_restored", request=request, actor=user, target=course, details={"version": version.number})
    return course


@transaction.atomic
def undo_restore(user, course_id, request=None):
    course = locked(user, course_id)
    _writable(course)
    backup = course.backups.first()
    if backup is None:
        raise CourseError("not_found", 404)
    _load(course, user, backup.snapshot)
    backup.delete()
    audit.record("course.restore_undone", request=request, actor=user, target=course)
    return course


# ---- Publishing -------------------------------------------------------------------------------------------------

@transaction.atomic
def publish(user, course_id, revision, note="", request=None):
    course = locked(user, course_id)
    _writable(course)
    if not user.has_perm("courses.publish_course"):
        raise CourseError("publish_denied", 403)
    if revision != course.revision:
        raise CourseError("stale_review", 409)
    draft = tree(course)
    if review(course, draft):
        raise CourseError("not_ready", 409)
    snap = snapshot(course, draft)
    fingerprint = digest(snap)
    last = course.versions.first()
    if last and last.digest == fingerprint:
        raise CourseError("no_changes", 409)
    number = (course.versions.aggregate(n=Max("number"))["n"] or 0) + 1
    version = CourseVersion.objects.create(
        course=course, number=number, snapshot=snap, digest=fingerprint, published_by=user,
        note=" ".join(str(note or "").split())[:300],
    )
    audit.record("course.published", request=request, actor=user, target=course,
                 details={"version": number, "digest": fingerprint})
    return version, {"state": state(course, user)}


@transaction.atomic
def set_archived(user, course_id, archived, request=None):
    course = locked(user, course_id)
    if bool(course.archived_at) != archived:
        course.archived_at = timezone.now() if archived else None
        course.save(update_fields=["archived_at"])
        audit.record("course.archived" if archived else "course.unarchived", request=request, actor=user, target=course)
    return course


# ---- Uploads ----------------------------------------------------------------------------------------------------

DOCUMENTS = {
    "pdf": "application/pdf",
    "docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    "pptx": "application/vnd.openxmlformats-officedocument.presentationml.presentation",
}
_OFFICE_PART = {"docx": "word/", "xlsx": "xl/", "pptx": "ppt/"}


def _read_image(raw):
    """Re-encode the picture: proves it is one, drops its metadata (including location) and bounds its size."""
    from PIL import Image, ImageOps, UnidentifiedImageError

    try:
        with Image.open(io.BytesIO(raw)) as opened:
            if opened.format not in {"PNG", "JPEG", "WEBP"} or opened.width * opened.height > 50_000_000:
                raise CourseError("image_type")
            lossless = opened.format == "PNG"
            image = ImageOps.exif_transpose(opened)
            image.load()
    except (UnidentifiedImageError, OSError, SyntaxError, Image.DecompressionBombError):
        raise CourseError("image_type") from None
    image.thumbnail((IMAGE_MAX_SIDE, IMAGE_MAX_SIDE))
    alpha = image.mode in {"RGBA", "LA", "PA"} or "transparency" in image.info
    out = io.BytesIO()
    if lossless or alpha:
        image.convert("RGBA" if alpha else "RGB").save(out, "PNG", optimize=True)
        content_type = "image/png"
    else:
        image.convert("RGB").save(out, "JPEG", quality=86, optimize=True)
        content_type = "image/jpeg"
    return out.getvalue(), content_type, image.width, image.height


def _read_document(raw, extension):
    if extension not in DOCUMENTS:
        raise CourseError("file_type")
    if extension == "pdf":
        ok = raw[:1024].lstrip().startswith(b"%PDF-")
    else:
        try:
            names = zipfile.ZipFile(io.BytesIO(raw)).namelist()
        except zipfile.BadZipFile:
            names = []
        ok = any(n.startswith(_OFFICE_PART[extension]) for n in names) and not any("vbaproject" in n.lower() for n in names)
    if not ok:
        raise CourseError("file_type")
    return DOCUMENTS[extension]


@transaction.atomic
def add_asset(user, course_id, kind, upload):
    course = locked(user, course_id)
    _writable(course)
    if upload is None or kind not in Asset.Kind.values:
        raise CourseError("file_type")
    if upload.size > MAX_UPLOAD_BYTES:
        raise CourseError("file_size")
    raw = upload.read()
    name = " ".join((upload.name or "").replace("\\", "/").rsplit("/", 1)[-1].split())[:200] or "file"
    width = height = None
    if kind == "image":
        raw, content_type, width, height = _read_image(raw)
    else:
        content_type = _read_document(raw, name.rsplit(".", 1)[-1].lower())
    asset = Asset.objects.create(course=course, kind=kind, name=name, content_type=content_type, size=len(raw),
                                 width=width, height=height, content=raw, uploaded_by=user)
    return asset_info(asset)
