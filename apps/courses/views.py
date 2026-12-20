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
from django.urls import reverse
from django.utils import timezone
from django.utils.formats import date_format
from django.utils.translation import get_language
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from apps.accounts.roles import has_management_access

from . import blocks, services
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


def _context(request, **extra):
    language = "en" if (get_language() or "ar").startswith("en") else "ar"
    return {"t": strings(language), "ui_language": language, "management": has_management_access(request.user), **extra}


def _moment(value):
    local = timezone.localtime(value)
    return f"{date_format(local, 'j F Y')} {local:%H:%M}"


# ---- Course list ------------------------------------------------------------------------------------------------

@author_page
@require_http_methods(["GET", "POST"])
def index(request):
    ctx = _context(request)
    t = ctx["t"]
    if request.method == "POST":
        try:
            course = services.create_course(request.user, request.POST.get("title"), request.POST.get("language"), request)
            return redirect("studio:editor", course.pk)
        except services.CourseError as exc:
            ctx["create_error"] = t[f"error_{exc.code}"]
    courses = services.editable_courses(request.user).select_related("owner").annotate(latest=Max("versions__number"))
    total = courses.count()
    stage = request.GET.get("stage", "")
    query = " ".join(request.GET.get("q", "").split())[:100]
    groups = {
        "": courses.filter(archived_at=None),
        "draft": courses.filter(archived_at=None, latest=None),
        "published": courses.filter(archived_at=None, latest__gte=1),
        "archived": courses.exclude(archived_at=None),
    }
    stage = stage if stage in groups else ""
    filters = [{"value": key, "label": t[f"filter_{key or 'all'}"], "count": groups[key].count(), "current": key == stage}
               for key in groups]
    chosen = groups[stage]
    if query:
        chosen = chosen.filter(title__icontains=query)
    page = Paginator(chosen.order_by("-updated_at"), PAGE_SIZE).get_page(request.GET.get("page"))
    rows = [_row(course, t, request.user) for course in page]
    ctx.update(rows=rows, page=page, filters=filters, stage=stage, query=query, total=total,
               searchable=total > 5 or bool(query))
    return render(request, "courses/index.html", ctx, status=400 if "create_error" in ctx else 200)


def _row(course, t, user):
    draft = services.tree(course)
    states = services.lesson_states(draft, services.review(course, draft))
    shape = [[{"state": states[str(x.pk)]} for x, _ in lessons] for _, lessons in draft if lessons]
    lessons = sum(len(group) for group in shape)
    parts = []
    if lessons:
        if len(shape) > 1:
            parts.append(count(t["count_modules"], len(shape)))
        parts.append(count(t["count_lessons"], lessons))
    if course.archived_at:
        status = t["status_archived"]
    elif course.latest:
        status = t["status_published"].replace("{n}", str(course.latest))
    else:
        status = t["status_draft"]
    changed = bool(course.latest) and course.versions.values_list("digest", flat=True).first() != services.digest(
        services.snapshot(course, draft))
    separator = "، " if t is strings("ar") else ", "
    return {
        "course": course, "shape": shape, "structure": separator.join(parts) or t["no_structure"], "status": status,
        "changed": changed and not course.archived_at,
        "ready_text": t["ready_of"].replace("{n}", str(sum(s == "ready" for s in states.values()))).replace(
            "{total}", str(lessons)) if lessons else "",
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
    return redirect("studio:index")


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
        "urls": {
            "course": reverse("studio:api_course", args=[course.pk]),
            "publish": reverse("studio:api_publish", args=[course.pk]),
            "assets": reverse("studio:api_assets", args=[course.pk]),
            "asset": reverse("studio:asset", args=["00000000-0000-0000-0000-000000000000"]),
            "preview": reverse("studio:preview", args=[course.pk]),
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
        return {"state": services.state(course, request.user), "csrf": get_token(request)}
    body = _body(request)
    return services.apply(request.user, course_id, body.get("op"), body)


@require_POST
@author_api
def api_publish(request, course_id):
    body = _body(request)
    version, result = services.publish(request.user, course_id, body.get("revision"), body.get("note"), request)
    return {"number": version.number, **result}


@require_POST
@author_api
def api_assets(request, course_id):
    return {"asset": services.add_asset(request.user, course_id, request.POST.get("kind"), request.FILES.get("file"))}


@author_page
@require_GET
def asset(request, asset_id):
    found = get_object_or_404(Asset.objects.filter(course__in=services.editable_courses(request.user)), pk=asset_id)
    response = HttpResponse(bytes(found.content), content_type=found.content_type)
    disposition = "inline" if found.kind == Asset.Kind.IMAGE else "attachment"
    response["Content-Disposition"] = f"{disposition}; filename*=UTF-8''{quote(found.name)}"
    response["Content-Security-Policy"] = "default-src 'none'; sandbox"
    response["Cache-Control"] = "private, max-age=31536000, immutable"
    return response


# ---- Preview: the learner's pages, drawn from the same snapshot that publishing stores ---------------------------

def _snapshot_for(request, course_id):
    course = get_object_or_404(services.editable_courses(request.user), pk=course_id)
    number = request.GET.get("version")
    if not number:
        return course, None, services.snapshot(course)
    version = get_object_or_404(course.versions, number=number if number.isdigit() else 0)
    return course, version, version.snapshot


def learner_context(snap, lesson_id=None):
    """Everything the learner templates use. Reads only the snapshot, so a preview cannot differ from what is published."""
    course = snap["course"]
    t = strings(course["language"])
    modules, flat = [], []
    for module in snap["modules"]:
        rows = []
        for lesson in module["lessons"]:
            flat.append({"id": lesson["id"], "title": lesson["title"] or t["l_untitled"], "number": len(flat) + 1,
                         "module": module["title"], "current": lesson["id"] == lesson_id, "source": lesson})
            rows.append(flat[-1])
        modules.append({"title": module["title"], "lessons": rows})
    at = next((n for n, x in enumerate(flat) if x["current"]), None)
    assets = {b["data"].get("asset") for x in flat for b in x["source"]["blocks"] if b["data"].get("asset")}
    known = {str(a.pk): a for a in Asset.objects.filter(pk__in=assets, course_id=course["id"]).defer("content")}
    context = {
        "course": course, "t": t, "modules": modules, "total": len(flat),
        "facts": [(label, value) for label, value in (
            (t["l_audience"], course["audience"]),
            (t["l_duration"], count(t["count_minutes"], course["minutes"]) if course["minutes"] else ""),
            (t["l_pass_mark"], f"{course['pass_mark']}%" if course["pass_mark"] else ""),
        ) if value],
        "first": flat[0] if flat else None,
    }
    if at is not None:
        lesson = flat[at]
        kinds = {pk: a.kind for pk, a in known.items()}
        context.update(
            lesson=lesson, previous=flat[at - 1] if at else None, next=flat[at + 1] if at + 1 < len(flat) else None,
            position=t["l_position"].replace("{n}", str(lesson["number"])).replace("{total}", str(len(flat))),
            blocks=[_learner_block(b, t, known, kinds) for b in lesson["source"]["blocks"]],
        )
    return context


def _learner_block(block, t, known, kinds):
    data = blocks.public_data(block["kind"], block["data"])
    item = {"id": block["id"], "kind": block["kind"], "data": data, "asset": known.get(data.get("asset")),
            "incomplete": bool(blocks.problems(block["kind"], block["data"], kinds)),
            "template": f"courses/learner/{block['kind']}.html"}
    if block["kind"] == "question":
        item["attempts"] = count(t["l_attempts"], data["attempts"]) if data["attempts"] else ""
    return item


@author_page
@require_GET
def preview(request, course_id, lesson_id=None):
    course, version, snap = _snapshot_for(request, course_id)
    ctx = learner_context(snap, str(lesson_id) if lesson_id else None)
    if lesson_id and "lesson" not in ctx:
        return redirect("studio:preview", course.pk)
    frame = _context(request)
    ctx.update(
        frame=frame["t"], ui_language=frame["ui_language"], version=version, query=f"?version={version.number}" if version else "",
        bar=frame["t"]["preview_version"].replace("{n}", str(version.number)) if version else frame["t"]["preview_bar"],
        course_id=course.pk, answer_url=reverse("studio:preview_answer", args=[course.pk]),
        note=frame["t"]["preview_note"], back_label=frame["t"]["preview_back"],
        back=reverse("studio:editor", args=[course.pk]) + (f"#lesson/{lesson_id}" if lesson_id else ""),
    )
    if course.archived_at:
        ctx.update(note=frame["t"]["archived_notice"], back_label=frame["t"]["courses"], back=reverse("studio:index"))
    return render(request, "courses/learner/lesson.html" if lesson_id else "courses/learner/cover.html", ctx)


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
