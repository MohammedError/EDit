"""The employee's side: their courses, a course, a lesson, what is left. Nothing here reads the draft."""

import datetime
import json
from functools import wraps

from django.contrib.auth.decorators import login_required
from django.http import Http404, HttpResponse, JsonResponse
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils import timezone, translation
from django.utils.formats import date_format
from django.utils.translation import get_language
from django.views.decorators.http import require_GET, require_POST

from apps.core import ratelimit

from . import covers, language, learning
from .models import Asset, CourseCertificate, Enrollment
from .certificates import check_url, picture
from .results_views import pdf_response
from .services import CourseError
from .strings import count, strings
from .views import asset_response, learner_context, mark_reveals, page_language

ANSWERS = ratelimit.Limit(120, 600)
NATIVE = {"ar": "العربية", "en": "English"}  # a language is named in its own script


def learner_page(view):
    @login_required(login_url="login")
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        request.employee = learning.employee_for(request.user)
        if request.employee is None:
            return render(request, "courses/learn/no_record.html", frame(request), status=403)
        # A course not begun yet is shown in the interface language in use now, so one screen has one language
        request.employee.reading_now = page_language()
        try:
            return view(request, *args, **kwargs)
        except CourseError as exc:
            raise Http404 from exc
    return wrapper


def frame(request, **extra):
    language = page_language()
    return {"frame": strings(language), "ui_language": language, "learning": True, **extra}


def _day(value, code=None):
    """A date in the language of the sentence it sits in (the interface unless a course language is given)."""
    if code:
        with translation.override(code):
            return date_format(value, "j F Y")
    return date_format(value, "j F Y")


def _due(t, due):
    """(sentence, overdue) for a course that is not completed yet."""
    if not due:
        return "", False
    late = due < timezone.localdate()
    return t["due_late" if late else "due"].replace("{date}", _day(due)), late


@learner_page
@require_GET
def journey(request):
    """The learner's own journey, from their own records only (apps/courses/journey.py)."""
    from . import journey as path

    ctx = frame(request)
    t = ctx["frame"]
    found = path.milestones(request.employee)
    months = []
    for month, items in path.by_month(found):
        rows = []
        for kind, when, details in items:
            if kind == "passed":
                text = t["j_passed"].replace("{score}", str(details["score"])) if details.get("score") is not None else t["j_passed_plain"]
            elif kind == "certificate":
                text = t["j_certificate"].replace("{number}", details.get("number", ""))
            elif kind == "returned":
                text = t["j_returned"].replace("{days}", str(details["days"]))
            else:
                text = t[f"j_{kind}"]
            rows.append({"kind": kind, "text": text, "date": _day(when), "title": details.get("title", ""),
                         "art": details.get("art", ""), "language": details.get("language", ""),
                         "url": reverse("learn:course", args=[details["course_id"]]) if details.get("course_id") else ""})
        months.append({"label": date_format(month, "F Y"), "rows": rows})
    total = path.summary(request.employee, found)
    # Joining is always there, so the page invites to a first course until something besides it has happened
    learned = any(kind != "joined" for kind, _, _ in found)
    ctx.update(months=months, total=total, learned=learned, since=t["j_since"].replace("{date}", _day(timezone.localtime(total["since"]))) if total["since"] else "")
    return render(request, "courses/learn/journey.html", ctx)


RETURN_AFTER_DAYS = 30  # away this long, the home welcomes the person back to the painting they left (research 2.2)


@learner_page
@require_GET
def home(request):
    """What is asked of this person first (required, by its date), then what they may take, then what they finished.
    Each course says why it reached them, from the facts their assignment matched."""
    from .training_views import why

    ctx = frame(request)
    t, today = ctx["frame"], timezone.localdate()
    begun, waiting, mine = learning.courses_of(request.employee)
    certified = set(CourseCertificate.objects.filter(enrollment__in=begun, status="valid").values_list("enrollment_id", flat=True))
    required, optional, done = [], [], []

    def about(row, course_id):
        members = mine.get(course_id, [])
        row["required"] = any(m.assignment.required for m in members)
        row["why"] = why(next((m.reason for m in members if m.assignment.required), members[0].reason if members else []), t) if members else ""
        row["note"] = next((m.assignment.note for m in members if m.assignment.note), "")
        due = learning.due_of(members)
        row["due"], row["late"] = _due(t, due)
        row["order"] = (not row["late"], due or datetime.date.max, row["title"])
        return row

    for enrollment in begun:
        raw = enrollment.version.snapshot
        standing = learning.Standing(raw, enrollment)
        row = _home_row(raw, standing, t, enrollment.language or raw["course"]["language"])
        if enrollment.completed_at:
            row["result"] = t["home_passed"] if enrollment.passed_at else t["home_not_passed"]
            row["passed"] = enrollment.passed_at is not None
            row["when"] = t["home_completed"].replace("{date}", _day(timezone.localtime(enrollment.completed_at)))
            row["url"] = reverse("learn:summary", args=[enrollment.course_id])
            if enrollment.pk in certified:
                row["certificate"] = reverse("learn:certificate", args=[enrollment.course_id])
            done.append(row)
            continue
        about(row, enrollment.course_id)
        row["started"] = True
        resume = row["lessons"].get(standing.resume["id"], {}) if standing.resume else {}
        row["resume"] = resume.get("title") or t["l_untitled"]
        row["resume_url"] = reverse("learn:lesson", args=[enrollment.course_id, standing.resume["id"]]) if standing.resume else row["url"]
        row["go"] = t["home_continue"]
        (required if row["required"] else optional).append(row)
    for version in waiting:
        members = mine.get(version.course_id, [])
        code = language.reading_language(version.snapshot, members[0].language if members else learning.wanted(request.employee))
        row = about(_home_row(version.snapshot, learning.Standing(version.snapshot), t, code), version.course_id)
        row.update(started=False, go=t["l_start"], resume=row["goal"], resume_url=row["url"])
        (required if row["required"] else optional).append(row)
    # Required first: what is late, then what is due soonest, then the rest. Begun courses come before new ones when
    # nothing else tells them apart.
    required.sort(key=lambda r: (r["order"][0], r["order"][1], not r["started"], r["order"][2]))
    optional.sort(key=lambda r: (not r["started"], r["title"]))
    focus = (required or optional or [None])[0]
    if focus:
        (required if focus in required else optional).remove(focus)
        if not focus["started"]:
            focus["progress"] = (" و" if ctx["ui_language"] == "ar" else " and ").join(focus["facts"])
    # The library lists what is not already shown above it, so no course appears twice on the page
    above = {r["id"] for r in required + optional + done + ([focus] if focus else [])}
    ctx["library"] = [r for r in _library(request, begun, t) if r["id"] not in above]
    # Presence: how many colleagues, never who, and nothing below learning.PRESENCE_MIN (decisions.md D4)
    for row in ctx["library"]:
        n = learning.presence(request.employee, row["id"], days=30)
        row["presence"] = t["presence_course"].replace("{n}", str(n)) if n else ""
    week = learning.presence(request.employee)
    ctx["presence"] = t["presence_week"].replace("{n}", str(week)) if week else ""
    ctx["library_any"] = learning.library().exists()
    greeting = t["greet_morning" if timezone.localtime().hour < 12 else "greet_evening"]
    last = max((e.last_activity_at for e in begun), default=None)
    if focus and focus.get("started") and last and timezone.now() - last >= datetime.timedelta(days=RETURN_AFTER_DAYS):
        greeting, ctx["returning"] = t["greet_back"], True
    owed = sum(1 for r in ([focus] if focus and focus["required"] else []) + required)
    ctx.update(focus=focus, required=required, optional=optional, done=done, owed=count(t["home_owed"], owed) if owed else "",
               greeting=greeting.replace("{name}", request.employee.first_name))
    # The people of EVES ARTS: approved portraits only, no names, nothing about anyone's learning (decisions.md D5)
    try:
        from apps.people.portraits import academy_portraits
        ctx["people"] = academy_portraits(request.employee)
    except ImportError:  # the portrait module is optional; the home works without it
        ctx["people"] = []
    return render(request, "courses/learn/home.html", ctx)


def _library(request, begun, t):
    """Every course open in the library, in the reader's language, with where this person stands in it."""
    mine = {e.course_id: e for e in begun}
    rows = []
    for course in learning.library().order_by("title"):
        enrollment = mine.get(course.pk)
        version = enrollment.version if enrollment else course.versions.first()
        raw = version.snapshot
        code = (enrollment.language if enrollment and enrollment.language else
                language.reading_language(raw, learning.wanted(request.employee)))
        row = _home_row(raw, learning.Standing(raw, enrollment), t, code)
        about = language.snapshot_in(raw, code)["course"]
        row["summary"] = about.get("summary", "")
        row["languages"] = [NATIVE[c] for c in language.ready_in(raw)]
        row["state"] = "done" if enrollment and enrollment.completed_at else "going" if enrollment else "new"
        row["state_text"] = t[f"lib_{row['state']}"]
        row["certificate"] = about.get("certificate", True)
        rows.append(row)
    return rows


@learner_page
@require_POST
def enrol(request, course_id):
    """Enrol yourself and go straight to where you are in the course."""
    enrollment, _ = learning.enrol(request.employee, course_id)
    standing = learning.Standing(enrollment.version.snapshot, enrollment)
    lessons = learning.lessons_of(enrollment.version.snapshot)
    target = standing.resume or (lessons[0] if lessons else None)
    if target is None:
        return redirect("learn:course", course_id=course_id)
    return redirect("learn:lesson", course_id=course_id, lesson_id=target["id"])


def _home_row(raw, standing, t, code):
    snap = language.snapshot_in(raw, code)
    course = snap["course"]
    facts = [count(t["count_lessons"], standing.total)]
    if course["minutes"]:
        time = count(t["count_minutes"], course["minutes"])
        facts.append(t["l_about_time"].replace("{time}", time) if course.get("minutes_estimated") else time)
    return {
        "id": course["id"], "art": covers.of(course), "painted": standing.done / max(standing.total, 1), "title": course["title"], "language": course["language"], "goal": course["goal"],
        "url": reverse("learn:course", args=[course["id"]]), "facts": facts, "lessons": {x["id"]: x for x in learning.lessons_of(snap)},
        "left": count(t["count_left_lessons"], standing.total - standing.done) if standing.done < standing.total else "",
        "progress": t["home_progress"].replace("{n}", str(standing.done)).replace("{total}", str(standing.total)),
    }


def _links(course_id):
    return {
        "cover": reverse("learn:course", args=[course_id]),
        "lesson": lambda pk: reverse("learn:lesson", args=[course_id, pk]),
        "asset": lambda pk: reverse("learn:asset", args=[course_id, pk]),
        "answer": reverse("learn:answer", args=[course_id]),
        "summary": reverse("learn:summary", args=[course_id]),
    }


def _course_context(request, version, enrollment, lesson_id=None):
    """Progress is worked out on the shared structure; everything shown is in the language this person reads it in."""
    standing = learning.Standing(version.snapshot, enrollment)
    code = learning.reading(request.employee, version, enrollment)
    snap = language.snapshot_in(version.snapshot, code)
    ctx = frame(request)
    ctx.update(learner_context(snap, _links(version.course_id), lesson_id))
    ready = language.ready_in(version.snapshot)
    ctx["reading"] = [{"code": c, "label": strings(c)[f"lang_{c}"], "current": c == code} for c in ready] if len(ready) > 1 else []
    ctx["seen"] = {x["id"]: x for x in learning.lessons_of(snap)}
    ctx["seen_blocks"] = {b["id"]: b for x in learning.lessons_of(snap) for b in x["blocks"]}
    t = ctx["t"]
    for module in ctx["modules"]:
        for item in module["lessons"]:
            item["state"] = standing.states[item["id"]]
            item["state_text"] = t[f"l_state_{item['state']}"]
    ctx.update(standing=standing, enrollment=enrollment, painted=standing.done / max(standing.total, 1),
               art_text=t["l_art_progress"].replace("{n}", str(standing.done)).replace("{total}", str(standing.total)))
    return ctx, standing


@learner_page
@require_GET
def course(request, course_id):
    version, enrollment = learning.find(request.employee, course_id)
    ctx, standing = _course_context(request, version, enrollment)
    t = ctx["t"]
    if enrollment:
        ctx["progress"] = t["l_progress"].replace("{n}", str(standing.done)).replace("{total}", str(standing.total))
        if standing.resume:
            left = [count(t["count_left_lessons"], standing.total - standing.done)]
            if version.snapshot["course"]["minutes"]:
                minutes = -(-version.snapshot["course"]["minutes"] * (standing.total - standing.done) // standing.total)
                left.append(t["l_time_left"].replace("{time}", count(t["count_minutes"], minutes)))
            ctx["left_line"] = (" و" if ctx["course"]["language"] == "ar" else " and ").join(left)
            ctx["action"] = {"url": ctx["links"]["lesson"](standing.resume["id"]), "label": t["l_resume"], "detail": ctx["seen"][standing.resume["id"]]["title"]}
        else:
            ctx["action"] = {"url": ctx["links"]["summary"], "label": t["l_summary"], "detail": ""}
        ctx["enrolled_on"] = t["lib_enrolled_on"].replace("{date}", _day(timezone.localtime(enrollment.started_at), ctx["course"]["language"]))
    else:
        ctx["enrol_url"] = reverse("learn:enrol", args=[course_id])
    snap = version.snapshot
    ctx["facts"] = list(ctx.get("facts", [])) + [
        (t["lib_lessons"], count(t["count_lessons"], standing.total)),
        (t["lib_languages"], " ".join(NATIVE[c] for c in language.ready_in(snap))),
    ]
    rule = t["lib_rule"]
    if snap["course"].get("pass_mark"):
        rule = rule + "\n" + t["lib_rule_mark"].replace("{mark}", str(snap["course"]["pass_mark"]))
    ctx["rule"] = rule
    # With a pass mark the rule above already says when the certificate is issued: it is not repeated as a fact
    if snap["course"].get("certificate", True) and not snap["course"].get("pass_mark"):
        ctx["facts"].append((t["lib_certificate"], t["lib_certificate_yes"]))
    return render(request, "courses/learner/cover.html", ctx)


@learner_page
@require_GET
def lesson(request, course_id, lesson_id):
    enrollment = learning.open_lesson(request.employee, course_id, lesson_id)
    if enrollment is None:  # for example a link to a lesson that a newer version no longer has
        return redirect("learn:course", course_id)
    ctx, standing = _course_context(request, enrollment.version, enrollment, str(lesson_id))
    # Opening this lesson for the first time may be all it asked for: the artwork then gains its part as the page opens.
    if enrollment.first_visit and standing.states[str(lesson_id)] == "ready":
        ctx["painted_from"] = (standing.done - 1) / standing.total
    source = {b["id"]: b for x in learning.lessons_of(enrollment.version.snapshot) for b in x["blocks"]}
    for item in ctx["blocks"]:
        if item["id"] in standing.records:
            state = learning.saved_state(enrollment, source[item["id"]], standing.records[item["id"]])
            if state:
                item["state"] = json.dumps(_worded(state, ctx["t"]), ensure_ascii=False)
    mark_reveals(ctx["blocks"])  # a paragraph that waited for an answer already given is shown at once
    # A designed experience over this lesson's own content, if one fits it (apps/courses/experiences.py).
    from . import experiences

    every = learning.lessons_of(enrollment.version.snapshot)
    shape = next((x for x in every if x["id"] == str(lesson_id)), None)
    if shape:
        ctx["experience"] = experiences.for_lesson(shape, learning.reading(request.employee, enrollment.version, enrollment), ctx["t"],
                                                   course=experiences.course_blocks(every))
    return render(request, "courses/learner/lesson.html", ctx)


def _worded(reply, t):
    left = reply.get("left")
    if "passed" in reply and not reply["passed"] and left is not None:
        reply["left_text"] = (t["l_retake_later"] if reply.get("retake") == "later"
                              else t["l_retake_undecided"] if reply.get("retake") == "undecided"
                              else count(t["l_attempts_left"], left) if left else t["l_no_attempts"])
    return reply


@learner_page
@require_GET
def summary(request, course_id):
    version, enrollment = learning.find(request.employee, course_id)
    if enrollment is None:
        return redirect("learn:course", course_id)
    ctx, standing = _course_context(request, version, enrollment)
    t, links = ctx["t"], ctx["links"]

    def rows(found):
        grouped = {}
        for entry in found:
            place = grouped.setdefault(entry["lesson"]["id"], {"title": ctx["seen"][entry["lesson"]["id"]]["title"], "rows": []})
            block = entry["block"] and ctx["seen_blocks"].get(entry["block"]["id"], entry["block"])
            place["rows"].append({"url": links["lesson"](entry["lesson"]["id"]) + (f"#a-{block['id']}" if block else ""),
                                  "text": t[f"l_left_{entry.get('code', 'again')}"],
                                  "detail": block["data"].get("prompt", "") if block and block["kind"] == "question" else ""})
        return list(grouped.values())

    done = enrollment.completed_at is not None
    ctx.update(left=rows(standing.left) if not done else [], again=[], done=done, passed=enrollment.passed_at is not None, score=enrollment.score)
    if done:
        with translation.override(ctx["course"]["language"]):  # the page speaks the course's language, so its date does too
            ctx["when"] = date_format(timezone.localtime(enrollment.completed_at), "j F Y")
        if enrollment.score is not None:
            ctx["score_line"] = t["l_score_line"].replace("{score}", str(enrollment.score)).replace("{mark}", str(ctx["course"]["pass_mark"] or 0))
        if not enrollment.passed_at:
            found = learning.retryable(version.snapshot, enrollment, standing)
            ctx["again"] = rows(found)
            ctx["waiting"] = bool(found) and all(entry.get("code") == "later" for entry in found)
        found = enrollment.certificates.filter(status=CourseCertificate.Status.VALID).first()
        if found:
            ctx["certificate"] = {
                "number": found.shown_id, "image": reverse("learn:certificate_image", args=[course_id]),
                "alt": t["l_certificate_image"].replace("{number}", found.shown_id), "line": t["l_certificate_ready"].replace("{number}", found.shown_id), "url": reverse("learn:certificate", args=[course_id]),
                "other": "ar" if found.language == "en" else "en", "check": check_url(found.public_id)}
        if enrollment.passed_at:
            ctx["unveil"] = _unveiling(request, enrollment, standing, t, found)
    return render(request, "courses/learn/summary.html", ctx)


def collection(employee):
    """The finished paintings, in the order they were earned: one for every course this person passed."""
    kept = []
    for enrollment in Enrollment.objects.filter(employee=employee, passed_at__isnull=False).select_related("version").order_by("passed_at"):
        raw = enrollment.version.snapshot
        course = language.snapshot_in(raw, enrollment.language or raw["course"]["language"])["course"]
        kept.append({"id": str(enrollment.course_id), "art": covers.of(raw["course"]), "title": course["title"],
                     "url": reverse("learn:summary", args=[enrollment.course_id])})
    return kept


def _unveiling(request, enrollment, standing, t, certificate):
    """What the unveiling needs: whether the veil is still down, the part of the painting the last lesson adds, the wall
    label (the course, who completed it, the place of this painting in their collection) and the sound preference."""
    kept = collection(request.employee)
    place = next((n for n, row in enumerate(kept, 1) if row["id"] == str(enrollment.course_id)), len(kept))
    ordinals = t["unveil_ordinals"].split()
    begun, waiting, _ = learning.courses_of(request.employee)
    open_courses = set(learning.library().values_list("id", flat=True)) - {e.course_id for e in begun}
    unfinished = [e for e in begun if not e.passed_at]
    name = certificate.holder_name if certificate else request.employee.full_name or request.employee.first_name
    return {
        "veiled": enrollment.unveiled_at is None,
        "url": reverse("learn:unveil", args=[enrollment.course_id]),
        "before": max(0.0, (standing.total - 1) / max(standing.total, 1)),
        "by": t["unveil_by"].replace("{name}", name),
        "place": (t["unveil_place"].replace("{ordinal}", ordinals[place - 1]) if place <= len(ordinals)
                  else t["unveil_place_n"].replace("{n}", str(place))),
        "others": [row for row in kept if row["id"] != str(enrollment.course_id)][-7:],
        "whole": not unfinished and not waiting and not open_courses and len(kept) > 1,
        "sound": bool(getattr(request.user, "celebration_sound", False)),
    }


@learner_page
@require_POST
def unveil(request, course_id):
    """The employee unveiled their painting: kept once, so the ceremony waits for them on any device until it happens."""
    _, enrollment = learning.find(request.employee, course_id)
    unveiled = False
    if enrollment is not None and enrollment.passed_at:
        Enrollment.objects.filter(pk=enrollment.pk, unveiled_at__isnull=True).update(unveiled_at=timezone.now())
        unveiled = True
    if request.headers.get("Accept", "").startswith("application/json"):
        return JsonResponse({"unveiled": unveiled})
    return redirect("learn:summary", course_id)


@learner_page
@require_GET
def certificate(request, course_id):
    found = CourseCertificate.objects.filter(enrollment__employee=request.employee, enrollment__course_id=course_id, status="valid").first()
    if found is None:
        raise Http404
    return pdf_response(found, request.GET.get("lang"), request.GET.get("paper"))


@learner_page
@require_GET
def certificate_image(request, course_id):
    """The certificate itself as a picture, drawn from the same PDF, for the moment it is earned."""
    found = CourseCertificate.objects.filter(enrollment__employee=request.employee, enrollment__course_id=course_id, status="valid").first()
    if found is None:
        raise Http404
    response = HttpResponse(picture(found), content_type="image/webp")
    response["Cache-Control"] = "private, max-age=600"
    return response


@require_POST
def answer(request, course_id):
    """JSON in and out, worded in the language of the course."""
    t = strings(get_language())
    if not request.user.is_authenticated:
        return JsonResponse({"error": "signed_out", "message": t["l_signed_out"]}, status=401)
    employee = learning.employee_for(request.user)
    try:
        if employee is None:
            raise CourseError("not_found", 404)
        enrollment = Enrollment.objects.select_related("version").filter(employee=employee, course_id=course_id).first()
        if enrollment:
            t = strings(language.reading_language(enrollment.version.snapshot, enrollment.language or enrollment.version.snapshot["course"]["language"]))
        if ratelimit.hit(f"learn:answer:{request.user.pk}", ANSWERS):
            raise CourseError("too_fast", 429)
        try:
            body = json.loads(request.body or b"{}")
        except ValueError:
            body = None
        if not isinstance(body, dict):
            raise CourseError("answer")
        return JsonResponse(_worded(learning.respond(employee, course_id, body.get("block"), body.get("answer")), t))
    except CourseError as exc:
        return JsonResponse({"error": exc.code, "message": t.get(f"error_{exc.code}", t["error_generic"])}, status=exc.status)


@learner_page
@require_GET
def asset(request, course_id, asset_id):
    version, _ = learning.find(request.employee, course_id)
    if not learning.uses_asset(version.snapshot, asset_id):
        raise Http404
    found = Asset.objects.filter(course_id=course_id, pk=asset_id).first()
    if found is None:
        raise Http404
    return asset_response(found)




@learner_page
@require_POST
def read_in(request, course_id):
    """The learner chooses the language they read a course in (among those it is ready in)."""
    learning.choose_language(request.employee, course_id, request.POST.get("language"))
    back = request.POST.get("next", "")
    return redirect(back if back.startswith("/learn/") else reverse("learn:course", args=[course_id]))
