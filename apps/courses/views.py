import json
from urllib.parse import quote

from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db.models import Max
from django.http import Http404, HttpResponse, JsonResponse
from django.middleware.csrf import get_token
from django.shortcuts import get_object_or_404, redirect, render
from django.templatetags.static import static
from django.urls import reverse
from django.utils import timezone
from django.utils.formats import date_format
from django.utils.safestring import mark_safe
from django.utils.translation import get_language
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from apps.accounts.roles import has_management_access
from apps.core.middleware import CSP

from . import audience, blocks, covers, language, services
from .models import Asset, Course
from .strings import count, strings

PAGE_SIZE = 20


def author_page(view):
    @login_required
    def wrapper(request, *args, **kwargs):
        if not services.can_author(request.user):
            raise PermissionDenied
        return view(request, *args, **kwargs)
    return wrapper


def author_api(view):
    """JSON in, JSON out: refusals carry a code and a sentence in the author's language, never an HTML page."""
    def wrapper(request, *args, **kwargs):
        t = strings(get_language())
        if not request.user.is_authenticated:
            return JsonResponse({"error": "signed_out", "message": t["signed_out"]}, status=401)
        try:
            if not services.can_author(request.user):
                raise services.CourseError("not_found", 404)
            return JsonResponse(view(request, *args, **kwargs))
        except services.CourseError as exc:
            message = t.get(f"error_{exc.code}", t["error_generic"])
            return JsonResponse({"error": exc.code, "message": message, **exc.extra}, status=exc.status)
    return wrapper


def _body(request):
    try:
        data = json.loads(request.body or b"{}")
    except ValueError:
        data = None
    if not isinstance(data, dict):
        raise services.CourseError("generic")
    return data


def page_language():
    return "en" if (get_language() or "ar").startswith("en") else "ar"


def _context(request, **extra):
    language = page_language()
    return {"t": strings(language), "ui_language": language, "management": has_management_access(request.user), **extra}


def _moment(value):
    local = timezone.localtime(value)
    if get_language() == "ar":  # times read with words and spaces, never a colon
        return f"{date_format(local, 'j F Y')} الساعة {local.hour} و{local.minute:02d}"
    return f"{date_format(local, 'j F Y')} at {local.hour} {local.minute:02d}"


# ---- Course list ------------------------------------------------------------------------------------------------

@author_page
@require_http_methods(["GET", "POST"])
def index(request):
    """The authoring center: one place to start a course, and the drafts that are on their way."""
    ctx = _context(request, section="studio")
    t = ctx["t"]
    if request.method == "POST":
        try:
            course = services.create_course(request.user, request.POST.get("title"), "", request, fallback=ctx["ui_language"])
            return redirect(reverse("studio:editor", args=[course.pk]) + "#about")
        except services.CourseError as exc:
            ctx["create_error"] = t[f"error_{exc.code}"]
    courses = services.editable_courses(request.user).filter(archived_at=None).annotate(latest=Max("versions__number"))
    drafts = [row for row in (_row(c, t, request.user) for c in courses.order_by("-updated_at")[:12]) if row["following"]]
    ctx.update(drafts=drafts[:6])
    return render(request, "courses/index.html", ctx, status=400 if "create_error" in ctx else 200)


@author_page
@require_GET
def courses(request):
    """Every course with where it stands: draft, published and open to employees, or archived."""
    ctx = _context(request, section="courses")
    t = ctx["t"]
    courses = services.editable_courses(request.user).select_related("owner").annotate(latest=Max("versions__number"))
    stage = request.GET.get("stage", "")
    query = " ".join(request.GET.get("q", "").split())[:100]
    groups = {
        "": courses.filter(archived_at=None),
        "published": courses.filter(archived_at=None, latest__gte=1),
        "draft": courses.filter(archived_at=None, latest=None),
        "archived": courses.exclude(archived_at=None),
    }
    stage = stage if stage in groups else ""
    filters = [{"value": key, "label": t[f"filter_{key or 'all'}"], "count": groups[key].count(), "current": key == stage}
               for key in groups]
    chosen = groups[stage].filter(title__icontains=query) if query else groups[stage]
    page = Paginator(chosen.order_by("-updated_at"), PAGE_SIZE).get_page(request.GET.get("page"))
    ctx.update(rows=[_row(course, t, request.user) for course in page], page=page, filters=filters, stage=stage, query=query,
               total=courses.count(), searchable=courses.count() > 5 or bool(query),
               can_open=request.user.is_superuser)
    return render(request, "courses/courses.html", ctx)


@author_page
def individual_section(request):
    """Training for one employee: name them first, then write it with the usual stages (apps/courses/individual.py)."""
    from . import individual

    ctx = _context(request, section="individual", name="", email="")
    t = ctx["t"]
    if request.method == "POST":
        ctx.update(name=request.POST.get("name", ""), email=request.POST.get("email", ""))
        try:
            course = individual.start(request.user, ctx["name"], ctx["email"], ctx["ui_language"], request=request)
            return redirect(reverse("studio:editor", args=[course.pk]) + "#about")
        except services.CourseError as exc:
            ctx["problem"] = t.get(f"error_{exc.code}", t["error_generic"])
    rows = []
    for course in individual.trainings().filter(pk__in=services.editable_courses(request.user).values("pk")):
        sent = course.assignments.filter(ended_at=None, personal=True).exists()
        published = course.versions.exists()
        rows.append({"course": course, "step": "share" if published else "about",
                     "state": t["individual_sent" if sent else "individual_ready" if published else "individual_draft"]})
    ctx["trainings"] = rows
    return render(request, "courses/individual.html", ctx, status=400 if "problem" in ctx else 200)


def _row(course, t, user):
    draft = services.tree(course)
    issues = services.review(course, draft)
    lessons = sum(len(x) for _, x in draft)
    modules = sum(1 for _, x in draft if x)
    parts = []
    if lessons:
        if modules > 1:
            parts.append(count(t["count_modules"], modules))
        parts.append(count(t["count_lessons"], lessons))
    if course.archived_at:
        status = t["status_archived"]
    elif course.latest:
        status = t["status_published"].replace("{n}", str(course.latest))
    else:
        status = t["status_draft"]
    changed = bool(course.latest) and course.versions.values_list("digest", flat=True).first() != services.digest(
        services.snapshot(course, draft))
    shared = bool(course.library_since) or course.assignments.filter(ended_at=None).exists()
    steps = services.steps_done(draft, issues, bool(course.latest), changed, shared)
    done = sum(steps.values())
    following = next((name for name in services.STEPS if not steps[name]), None)
    art = covers.known(course.cover) or covers.default_for(course.pk)
    separator = " و" if t is strings("ar") else " and "  # facts read as words, not a comma list
    return {
        "course": course, "art": art, "svg": mark_safe(covers.svg(art, done / len(steps))), "structure": separator.join(parts) or t["no_structure"],
        "status": status, "changed": changed and not course.archived_at, "progress": t["art_progress"].replace("{n}", str(done)),
        "following": t["continue_at"].replace("{name}", t[f"step_{following}"]) if following and not course.archived_at else "", "step": following,
        "steps": [{"name": name, "label": t[f"step_{name}"], "done": steps[name]} for name in services.STEPS],
        "published": bool(course.latest), "library": bool(course.library_since),
        "personal": bool(course.recipient_email) or course.assignments.filter(ended_at=None, personal=True).exists(),
        "updated": t["updated"].replace("{when}", _moment(course.updated_at)),
        "owner": t["by"].replace("{name}", course.owner.get_full_name()) if course.owner_id != user.pk else "",
    }


@author_page
@require_POST
def archive(request, course_id):
    try:
        services.set_archived(request.user, course_id, request.POST.get("archived") == "1", request)
    except services.CourseError as exc:
        raise Http404 from exc
    return redirect("studio:courses")


# ---- Editor -----------------------------------------------------------------------------------------------------

@author_page
@require_GET
def editor(request, course_id):
    course = get_object_or_404(services.editable_courses(request.user), pk=course_id)
    if course.archived_at:  # readable, not editable
        return redirect("studio:preview", course.pk)
    ctx = _context(request, course=course)
    ctx["config"] = {
        "user": request.user.pk, "timezone": settings.TIME_ZONE, "language": ctx["ui_language"], "strings": ctx["t"],
        "answers": {code: [strings(code)["true"], strings(code)["false"]] for code in Course.Language.values}, "kinds": {
            "content": blocks.CONTENT_KINDS, "activity": blocks.ACTIVITY_KINDS},
        "covers": [{"name": name, "label": covers.LABELS[ctx["ui_language"]][name], "src": static(f"studio/covers/{name}.svg"), "dark": covers.ARTS[name][2]} for name in covers.NAMES],
        # The company's own units with head counts, for the author to say who the course is for. Numbers, no names.
        "units": audience.options(),
        "purposes": list(Course.Purpose.values),
        "content_languages": [[code, label] for code, label in Course.Language.choices],
        "urls": {
            "course": reverse("studio:api_course", args=[course.pk]),
            "publish": reverse("studio:api_publish", args=[course.pk]),
            "intended": reverse("studio:api_intended", args=[course.pk]),
            "assign": reverse("assignments:new", args=[course.pk]) if request.user.has_perm("courses.assign_course") else "",
            "history": reverse("studio:api_history", args=[course.pk]),
            "certificate": reverse("studio:certificate_sample", args=[course.pk]),
            "learn": reverse("learn:home"),
            "assets": reverse("studio:api_assets", args=[course.pk]),
            "asset": reverse("studio:asset", args=["00000000-0000-0000-0000-000000000000"]),
            "preview": reverse("studio:preview", args=[course.pk]),
            "links": reverse("studio:api_links", args=[course.pk]),
            "share": reverse("studio:api_share", args=[course.pk]),
            "share_preview": reverse("studio:share_preview", args=[course.pk]),
            "signin": reverse("login") + "?next=" + quote(request.path),
        },
    }
    return render(request, "courses/editor.html", ctx)


@require_http_methods(["GET", "POST"])
@author_api
def api_course(request, course_id):
    if request.method == "GET":
        course = services.editable_courses(request.user).filter(pk=course_id).first()
        if course is None:
            raise services.CourseError("not_found", 404)
        # The token changes at sign-in, so an editor left open in another tab picks up the new one here.
        return {"state": services.state(course, request.user, request.GET.get("language")), "csrf": get_token(request)}
    body = _body(request)
    return services.apply(request.user, course_id, body.get("op"), body)


@require_POST
@author_api
def api_publish(request, course_id):
    body = _body(request)
    version, result = services.publish(request.user, course_id, body.get("revision"), body.get("note"), request)
    return {"number": version.number, "state": services.state(version.course, request.user, body.get("language"))}


@require_http_methods(["GET", "POST"])
@author_api
def api_history(request, course_id):
    """GET: what was deleted lately. POST: put an older version in the draft, or take that back."""
    if request.method == "GET":
        course = services.editable_courses(request.user).filter(pk=course_id).first()
        if course is None:
            raise services.CourseError("not_found", 404)
        return {"trash": services.trash(course)}
    body = _body(request)
    if body.get("action") == "undo":
        course = services.undo_restore(request.user, course_id, request)
    else:
        course = services.restore_version(request.user, course_id, body.get("number"), request)
    return {"state": services.state(course, request.user, body.get("language"))}


@require_POST
@author_api
def api_intended(request, course_id):
    """Head counts for an audience the author is describing, before it is saved. Numbers only, never names."""
    course = services.editable_courses(request.user).filter(pk=course_id).first()
    if course is None:
        raise services.CourseError("not_found", 404)
    rule = audience.clean(_body(request).get("rule"))
    return {"intended": {"rule": rule, "total": None} if audience.is_empty(rule) else {"rule": rule, **audience.breakdown(audience.matching(rule))}}


@require_POST
@author_api
def api_assets(request, course_id):
    return {"asset": services.add_asset(request.user, course_id, request.POST.get("kind"), request.FILES.get("file"))}


@author_page
@require_GET
def certificate_sample(request, course_id):
    """What this course's certificate will look like, marked as a sample. It has no number that could be checked."""
    from types import SimpleNamespace

    from .certificates import render as certificate_pdf

    course = get_object_or_404(services.editable_courses(request.user), pk=course_id)
    t = strings(course.language)
    sample = SimpleNamespace(holder_name=t["sample_name"], title=course.title, language=course.language, public_id="AC-XXXX-XXXX-XXXX",
                             cover=covers.known(course.cover) or covers.default_for(course.pk), completed_at=timezone.now(), issued_at=timezone.now())
    response = HttpResponse(certificate_pdf(sample, sample=True), content_type="application/pdf")
    response["Content-Disposition"] = 'inline; filename="certificate-sample.pdf"'
    response["Cache-Control"] = "private, no-store"
    return response


@author_page
@require_GET
def asset(request, asset_id):
    return asset_response(
        get_object_or_404(Asset.objects.filter(course__in=services.editable_courses(request.user)), pk=asset_id))


def asset_response(found):
    response = HttpResponse(bytes(found.content), content_type=found.content_type)
    disposition = "inline" if found.kind == Asset.Kind.IMAGE else "attachment"
    response["Content-Disposition"] = f"{disposition}; filename*=UTF-8''{quote(found.name)}"
    response["Content-Security-Policy"] = "default-src 'none'; sandbox"
    response["Cache-Control"] = "private, max-age=31536000, immutable"
    return response


# ---- Preview: the learner's pages, drawn from the same snapshot that publishing stores ---------------------------

def _snapshot_for(request, course_id):
    """The draft (or a published version) as a reader of the chosen language sees it. A draft is shown in a language
    even before every word is written, so the author can see what is still missing."""
    course = get_object_or_404(services.editable_courses(request.user), pk=course_id)
    code = request.GET.get("language") or course.language
    number = request.GET.get("version")
    if not number:
        return course, None, language.snapshot_in(services.snapshot(course), code, force=code in course.offered)
    version = get_object_or_404(course.versions, number=number if number.isdigit() else 0)
    return course, version, language.snapshot_in(version.snapshot, code)


def learner_context(snap, links, lesson_id=None):
    """Everything the learner templates use, for the preview and for employees alike. Reads only the snapshot, so a
    preview cannot differ from what is published. `links` says where lessons, files and answers live."""
    course = snap["course"]
    t = strings(course["language"])
    modules, flat = [], []
    for module in snap["modules"]:
        rows = []
        for lesson in module["lessons"]:
            asks = sum(1 for b in lesson["blocks"] if b["kind"] == "question")
            flat.append({"id": lesson["id"], "title": lesson["title"] or t["l_untitled"], "number": len(flat) + 1,
                         "module": module["title"], "current": lesson["id"] == lesson_id, "source": lesson,
                         "url": links["lesson"](lesson["id"]),
                         # What the lesson asks of the learner, said in the mono voice beside its title (htb-academy.md)
                         "asks": count(t["count_questions"], asks) if asks else ""})
            rows.append(flat[-1])
        modules.append({"title": module["title"], "lessons": rows})
    at = next((n for n, x in enumerate(flat) if x["current"]), None)
    assets = {b["data"].get("asset") for x in flat for b in x["source"]["blocks"] if b["data"].get("asset")}
    known = {str(a.pk): a for a in Asset.objects.filter(pk__in=assets, course_id=course["id"]).defer("content")}
    context = {
        "course": course, "art": covers.of(course), "painted": 0, "t": t, "modules": modules, "total": len(flat), "links": links,
        "facts": [(label, value) for label, value in (
            (t["l_audience"], course["audience"]),
            (t["l_duration"], count(t["count_minutes"], course["minutes"]) if course["minutes"] else ""),
            (t["l_pass_mark"], f"{course['pass_mark']} {t['percent']}" if course["pass_mark"] else ""),
        ) if value],
        "first": flat[0] if flat else None,
        # The short measures the course's plate shows in the mono: how many lessons, how long, the mark to pass.
        "measures": [value for value in (
            count(t["count_lessons"], len(flat)) if flat else "",
            count(t["count_minutes"], course["minutes"]) if course["minutes"] else "",
            f"{t['l_pass_mark']} {course['pass_mark']} {t['percent']}" if course["pass_mark"] else "",
        ) if value],
    }
    if at is not None:
        lesson = flat[at]
        kinds = {pk: a.kind for pk, a in known.items()}
        context.update(
            lesson=lesson, previous=flat[at - 1] if at else None, next=flat[at + 1] if at + 1 < len(flat) else None,
            position=t["l_position"].replace("{n}", str(lesson["number"])).replace("{total}", str(len(flat))),
            blocks=mark_shape(mark_reveals([_learner_block(b, t, known, kinds, links) for b in lesson["source"]["blocks"]])),
        )
    return context


def mark_shape(items):
    """The parts of a lesson that the page sets apart: its first paragraph is the lead under the title, and the last
    paragraph or notice before the sources is its closing, the idea to keep. Only plain text can lead and only text that
    is always shown can lead or close; anything else leaves the lesson as it is."""
    first = items[0] if items else None
    if first and first["kind"] == "text" and not first.get("after") and not first["incomplete"]:
        first["lead"] = True
    for item in reversed(items):
        if item["kind"] in {"sources", "divider"}:
            continue
        if item["kind"] in {"text", "notice"} and not item.get("after") and not item.get("lead") and not item["incomplete"]:
            item["closing"] = True
        break
    return items


def mark_reveals(items):
    """A reveal waits for the practice question just before it: until that question has an answer the paragraph is
    sent hidden, and the page shows it the moment an answer is marked. A reveal with no practice question before it,
    or after a scored one (whose explanation may wait for the retake), is simply shown."""
    asked = None
    for item in items:
        if item["kind"] == "question":
            asked = item if not item["data"]["required"] else None
        elif item["kind"] in {"text", "notice"} and item["data"].get("reveal"):
            item["waits"] = asked["id"] if asked and "state" not in asked else ""
            item["after"] = asked["id"] if asked else ""
    return items


def _learner_block(block, t, known, kinds, links):
    data = blocks.public_data(block["kind"], block["data"])
    item = {"id": block["id"], "kind": block["kind"], "data": data, "asset": known.get(data.get("asset")),
            "asset_url": links["asset"](data["asset"]) if data.get("asset") else "",
            "incomplete": bool(blocks.problems(block["kind"], block["data"], kinds)),
            "template": f"courses/learner/{block['kind']}.html"}
    if block["kind"] == "question":
        item["attempts"] = count(t["l_attempts"], data["attempts"]) if data["attempts"] else ""
    return item


@author_page
@require_GET
def preview(request, course_id, lesson_id=None):
    course, version, snap = _snapshot_for(request, course_id)
    from urllib.parse import urlencode

    wanted = {k: v for k, v in (("version", version.number if version else ""), ("language", request.GET.get("language", ""))) if v}
    query = f"?{urlencode(wanted)}" if wanted else ""
    links = {
        "cover": reverse("studio:preview", args=[course.pk]) + query,
        "lesson": lambda pk: reverse("studio:preview_lesson", args=[course.pk, pk]) + query,
        "asset": lambda pk: reverse("studio:asset", args=[pk]),
        "answer": reverse("studio:preview_answer", args=[course.pk]) + query,
    }
    ctx = learner_context(snap, links, str(lesson_id) if lesson_id else None)
    if lesson_id and "lesson" not in ctx:
        return redirect("studio:preview", course.pk)
    frame = _context(request)
    ctx.update(
        frame=frame["t"], ui_language=frame["ui_language"], preview=True,
        bar=frame["t"]["preview_version"].replace("{n}", str(version.number)) if version else frame["t"]["preview_bar"],
        note=frame["t"]["preview_note"], back_label=frame["t"]["preview_back"],
        back=reverse("studio:editor", args=[course.pk]) + (f"#lesson/{lesson_id}" if lesson_id else ""),
    )
    if course.archived_at:
        ctx.update(note=frame["t"]["archived_notice"], back_label=frame["t"]["courses"], back=reverse("studio:index"))
    ctx["embedded"] = request.GET.get("embed") == "1"
    if lesson_id:  # the preview shows a lesson's designed experience exactly as the employee will see it
        from . import experiences, learning

        every = learning.lessons_of(snap)
        shape = next((x for x in every if x["id"] == str(lesson_id)), None)
        if shape:
            ctx["experience"] = experiences.for_lesson(shape, request.GET.get("language") or course.language, ctx["t"], draft=True,
                                                       course=experiences.course_blocks(every))
    response = render(request, "courses/learner/lesson.html" if lesson_id else "courses/learner/cover.html", ctx)
    if ctx["embedded"]:  # shown beside the editor: our own pages may frame it, nobody else
        response["X-Frame-Options"] = "SAMEORIGIN"
        response["Content-Security-Policy"] = CSP.replace("frame-ancestors 'none'", "frame-ancestors 'self'")
    return response


@require_POST
@author_api
def preview_answer(request, course_id):
    """Marks with the real rules and stores nothing."""
    _course, _version, snap = _snapshot_for(request, course_id)
    body = _body(request)
    block = next((b for m in snap["modules"] for x in m["lessons"] for b in x["blocks"]
                  if b["id"] == body.get("block") and b["kind"] == "question"), None)
    if block is None:
        raise services.CourseError("not_found", 404)
    try:
        return blocks.mark(block["data"], body.get("answer"))
    except blocks.InvalidAnswer:
        raise services.CourseError("answer") from None


@require_http_methods(["GET", "POST"])
@author_api
def api_links(request, course_id):
    """POST starts a check of the course's links on the worker; GET reads how it went."""
    from django.core.cache import cache

    from . import links
    from .tasks import check_course_links

    course = services.editable_courses(request.user).filter(pk=course_id).first()
    if course is None:
        raise services.CourseError("not_found", 404)
    if request.method == "POST":
        cache.set(links.key(course.pk), {"state": "checking"}, 600)
        check_course_links.delay(str(course.pk))
    return cache.get(links.key(course.pk)) or {"state": "none"}


@require_http_methods(["GET", "POST"])
@author_api
def api_share(request, course_id):
    """Who a published course reaches: GET the state; POST one action (library, general, preview, personal, end, move)."""
    from . import assigning, learning, sharing

    course = services.editable_courses(request.user).filter(pk=course_id).first()
    if course is None:
        raise services.CourseError("not_found", 404)
    if request.method == "GET":
        if request.GET.get("email"):
            return sharing.email_status(request.user, course.pk, int(request.GET["email"]) if request.GET["email"].isdigit() else 0)
        return {"share": sharing.state(course)}
    body = _body(request)
    action = body.get("action")
    if action == "library":
        sharing.open_library(request.user, course.pk, body.get("open") is True, request=request)
    elif action == "general":
        sharing.assign_general(request.user, course.pk, body, request=request)
    elif action == "preview":
        return {"preview": sharing.preview(request.user, course.pk, body)}
    elif action == "personal":
        email, created = sharing.assign_personal(request.user, course.pk, body, request=request)
        course.refresh_from_db()
        return {"email": {"id": email.pk, "status": email.status, "new": created}, "share": sharing.state(course)}
    elif action == "end":
        assignment = course.assignments.filter(pk=body.get("assignment")).first()
        if assignment is None:
            raise services.CourseError("not_found", 404)
        assigning.end(request.user, assignment.pk, request=request)
    elif action == "move":  # unfinished learners to the newest version; completed results are never touched
        learning.move_learners(request.user, course.pk, request)
    else:
        raise services.CourseError("not_found", 404)
    course.refresh_from_db()
    return {"share": sharing.state(course)}


@author_page
@require_GET
def share_preview(request, course_id):
    """The email to one employee exactly as it would be sent, shown in a frame beside the form. Its own narrow policy:
    inline styles (mail apps need them), our own images, framed by our own pages only, nothing else."""

    from . import sharing

    course = get_object_or_404(services.editable_courses(request.user), pk=course_id)
    try:
        found = sharing.preview(request.user, course.pk, request.GET.dict())
    except services.CourseError as exc:
        raise Http404 from exc
    response = HttpResponse(found["html"])  # its pictures are on this site (mail.asset_url), allowed by img-src 'self'
    response["Content-Security-Policy"] = "default-src 'none'; style-src 'unsafe-inline'; img-src 'self'; frame-ancestors 'self'"
    response["X-Frame-Options"] = "SAMEORIGIN"
    response["Referrer-Policy"] = "no-referrer"
    return response
