"""The Communication Center: what is worth sending, writing it, seeing it as it arrives, agreeing to it, and what became of it."""

import base64
import datetime

from django.conf import settings
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.http import Http404, HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.formats import date_format
from django.views.decorators.clickjacking import xframe_options_sameorigin
from django.views.decorators.http import require_GET, require_POST

from apps.accounts.roles import permission_required_403
from apps.campaigns import email_service
from apps.core import ratelimit
from apps.courses import covers, learning, mail
from apps.courses.models import Course, CourseVersion, Enrollment
from apps.courses.strings import count
from apps.courses.views import page_language
from apps.outbox.models import OutboundEmail
from apps.people.models import Branch, Department, EmployeeGroup

from . import services
from .copy import words
from .models import Mailing

TESTS = ratelimit.Limit(10, 3600)
VIEW, SEND = "mailings.view_mailing", "mailings.send_mailing"
UNITS = {"departments": Department, "branches": Branch, "groups": EmployeeGroup}
NAMES_SHOWN = 60


def _page(request, template, status=200, **extra):
    t = words(page_language())
    mode = "" if settings.EMAIL_TEST_MODE or email_service.sending_allowed() else t["mode_off"]  # test mode is said at the top of every page
    return render(request, template, {"t": t, "mode": mode, "may_send": request.user.has_perm(SEND), "ui_language": page_language(), **extra}, status=status)


def _when(value):
    from apps.core.templatetags.plain import moment

    return moment(value)  # 22 December 2026 at 14 05, never with commas or colons


def _day(value):
    return date_format(value, "j F Y")


def _title(mailing, t):
    return mailing.course.title if mailing.course_id else getattr(mailing, f"subject_{page_language()}") or mailing.subject_ar or mailing.subject_en or t["no_course"]


def _explain(t, code, values):
    """A problem in words. Numbers of people are worded with the rest of the sentence."""
    text = t[f"problem_{code}"]
    return text.replace("{people}", count(t["people"], values["n"])) if "n" in values else text


@permission_required_403(VIEW)
@require_GET
def index(request):
    t, sent = words(page_language()), Mailing.Status.SENT
    everything = Mailing.objects.select_related("course", "created_by", "confirmed_by")
    waiting = [{"mailing": m, "title": _title(m, t), "kind": t[f"kind_{m.kind}"], "state": t[f"state_{m.status}"],
                "when": t["scheduled_at"].replace("{when}", _when(m.scheduled_for)) if m.status == "scheduled" else _when(m.updated_at)}
               for m in everything.filter(status__in=["scheduled", "draft"]).order_by("-status", "scheduled_for", "-updated_at")[:30]]
    page = Paginator(everything.filter(status=sent).order_by("-sent_at").annotate(
        total=Count("recipients"), trouble=Count("recipients", filter=Q(recipients__email__status__in=["failed", "blocked", "bounced"]))), 25).get_page(request.GET.get("page"))
    rows = [{"mailing": m, "title": _title(m, t), "kind": t[f"kind_{m.kind}"], "when": _when(m.sent_at)} for m in page]
    now = [{**s, "art": covers.known(s["course"].cover) or covers.default_for(s["course"].pk), "label": t[f"now_{s['kind']}"].replace("{people}", count(t["people"], s["count"])).replace("{date}", _day(s["due"]) if s["due"] else "")}
           for s in services.suggestions()]
    month = timezone.now() - datetime.timedelta(days=30)
    auto = OutboundEmail.objects.filter(created_at__gte=month, options__mailing__isnull=True)
    automatic = [(t["auto_signin"], ""), (t["auto_passed"], t["auto_count"].replace("{n}", str(auto.filter(kind="course_passed").count()))),
                 (t["auto_due"], t["auto_count"].replace("{n}", str(auto.filter(kind="course_reminder").count())))]
    return _page(request, "mailings/index.html", now=now, waiting=waiting, rows=rows, page=page, automatic=automatic)


@permission_required_403(SEND)
@require_POST
def create(request):
    """Starts a draft. From a suggestion it arrives with its kind and course already chosen."""
    kind = request.POST.get("kind")
    course = Course.objects.filter(pk=request.POST["course"]).first() if _is_uuid(request.POST.get("course")) else None
    mailing = Mailing.objects.create(kind=kind if kind in Mailing.Kind.values else Mailing.Kind.INVITE, course=course, created_by=request.user)
    return redirect("mailings:page", mailing.pk)


def _is_uuid(value):
    import uuid

    try:
        uuid.UUID(str(value))
    except ValueError:
        return False
    return True


def _draft(pk):
    return get_object_or_404(Mailing.objects.select_related("course"), pk=pk, status=Mailing.Status.DRAFT)


def _apply(mailing, data):
    if data.get("kind") in Mailing.Kind.values:
        mailing.kind = data["kind"]
    mailing.course = None if mailing.kind == Mailing.Kind.NOTICE or not _is_uuid(data.get("course")) else Course.objects.filter(pk=data["course"]).first()
    mailing.scope = data["scope"] if data.get("scope") in Mailing.Scope.values else Mailing.Scope.ALL
    for name in ("subject_ar", "subject_en"):
        setattr(mailing, name, " ".join(data.get(name, "").split())[:140])
    for name in ("note_ar", "note_en"):
        setattr(mailing, name, data.get(name, "").replace("\r\n", "\n").strip()[:2000])
    mailing.rest = data.get("rest") == "1"
    mailing.save()
    for name, model in UNITS.items():
        getattr(mailing, name).set(model.objects.filter(pk__in=[x for x in data.getlist(name) if x.isdigit()]) if name == mailing.scope else [])


def _standing(mailing):
    """Everything the page says about a draft that depends on people, for the first view and after each save."""
    t, found = words(page_language()), services.audience(mailing)
    trouble = [_explain(t, code, values) for code, values in services.problems(mailing, found)]
    n, over = found["count"], services.over_cap(found["count"])
    shown = list(found["people"].select_related("department")[:NAMES_SHOWN])
    left = []
    if found["resting"]:
        left.append(t["resting"].replace("{people}", count(t["people"], found["resting"])))
    if found["unreachable"]:
        left.append(t["unreachable"].replace("{people}", count(t["people"], found["unreachable"])))
    if over:
        left.append(t["cap"].replace("{n}", str(over)))
    to = count(t["to_people"], n)
    return {"count": n, "line": t["count"].replace("{people}", to) if n else t["count_none"], "left": left, "problems": trouble, "ready": not trouble,
            "names": [{"name": p.full_name, "unit": p.department.name if p.department else ""} for p in shown],
            "more": t["who_more"].replace("{n}", str(n - len(shown))) if n > len(shown) else "", "concerns": t[f"who_{mailing.kind}"],
            "send_now": t["send_now"].replace("{people}", to), "send_later": t["send_later"].replace("{people}", to),
            "type_number": t["type_number"].replace("{n}", str(n)) if n >= services.TYPE_THE_NUMBER_FROM else "", "look_note": t["look_as"] if n else t["look_sample"]}


@permission_required_403(VIEW)
@require_GET
def page(request, pk):
    t = words(page_language())
    mailing = get_object_or_404(Mailing.objects.select_related("course", "created_by", "confirmed_by"), pk=pk)
    if mailing.status == Mailing.Status.DRAFT:
        if not request.user.has_perm(SEND):
            raise Http404
        open_courses = list(learning.assigned_courses().order_by("title"))
        courses = list(open_courses) + ([mailing.course] if mailing.course and mailing.course not in open_courses else [])
        units = [{"name": name, "chosen": set(getattr(mailing, name).values_list("pk", flat=True)), "all": model.objects.order_by("name")} for name, model in UNITS.items()]
        return _page(request, "mailings/compose.html", mailing=mailing, courses=courses, units=units, standing=_standing(mailing),
                     kinds=[(k, t[f"say_{k}"]) for k in Mailing.Kind.values], scopes=[(s, t[f"scope_{s}"]) for s in Mailing.Scope.values],
                     languages=[{"code": c, "label": t[f"in_{c}"], "subject": getattr(mailing, f"subject_{c}"), "note": getattr(mailing, f"note_{c}"),
                                 "dir": "rtl" if c == "ar" else "ltr"} for c in (("ar", "en") if page_language() == "ar" else ("en", "ar"))])
    people = mailing.recipients.select_related("employee__department", "email")
    tally = {k: n for k, n in people.order_by().values_list("email__status").annotate(n=Count("id"))}
    rows = Paginator(people, 50).get_page(request.GET.get("page"))
    found = [{"name": r.employee.full_name, "unit": r.employee.department.name if r.employee.department else "", "language": t[f"language_{r.email.language if r.email else r.employee.preferred_language}"],
              "status": t[f"st_{r.email.status}"] if r.email else t["st_none"], "bad": bool(r.email and r.email.status in ("failed", "bounced", "blocked")), "error": r.email.last_error if r.email else ""} for r in rows]
    mend = services.mendable(mailing).count()
    reason = mailing.cancel_reason and _explain(t, mailing.cancel_reason, {} if not mailing.cancel_reason.startswith("words_") else {"n": 0})
    return _page(request, "mailings/sent.html", mailing=mailing, title=_title(mailing, t), kind=t[f"kind_{mailing.kind}"], state=t[f"state_{mailing.status}"],
                 when=_when(mailing.sent_at or mailing.scheduled_for or mailing.updated_at), tally=[(t[f"st_{k or 'none'}"], n) for k, n in tally.items()], page=rows, rows=found,
                 retry_label=t["retry"].replace("{people}", count(t["to_people"], mend)) if mend else "", reason=t["cancelled_because"].replace("{reason}", reason) if reason else "")


@permission_required_403(SEND)
@require_POST
def save(request, pk):
    mailing = _draft(pk)
    _apply(mailing, request.POST)
    if request.headers.get("X-Requested-With") == "fetch":
        return JsonResponse(_standing(mailing))
    return redirect("mailings:page", mailing.pk)


def _rendered(mailing, language):
    """The message as its first recipient in that language gets it, else as someone who has not started would."""
    found = services.audience(mailing)
    person = found["people"].filter(preferred_language=language).first() or found["people"].first()
    name, note = (person.first_name if person else ""), getattr(mailing, f"note_{language}")
    if mailing.kind == Mailing.Kind.NOTICE:
        return mail.notice_message(language, name=name, subject=getattr(mailing, f"subject_{language}"), note=note)
    opening = found["opening"] or (mailing.course_id and learning.reach_of(mailing.course_id))
    version = CourseVersion.objects.filter(course=mailing.course_id).first() if mailing.course_id else None
    if not opening or version is None or (mailing.kind == Mailing.Kind.DUE and not opening.due_on):
        return None
    enrollment = Enrollment.objects.select_related("version").filter(course=mailing.course_id, employee=person).first() if person else None
    return mail.course_message(services.OUTBOX_KIND[mailing.kind], language, name=name, opening=opening, version=enrollment.version if enrollment else version, enrollment=enrollment, note=note)


@permission_required_403(VIEW)
@require_GET
@xframe_options_sameorigin
def look(request, pk, language):
    """The email itself, shown in a frame. Its pictures are put in place of their attachment addresses."""
    mailing = get_object_or_404(Mailing.objects.select_related("course"), pk=pk)
    made = _rendered(mailing, language) if language in ("ar", "en") else None
    html = ""
    if made:
        html = made[0].html
        for cid, picture in made[2]:
            html = html.replace(f"cid:{cid}", "data:image/png;base64," + base64.b64encode(picture).decode())
    response = HttpResponse(html)
    response.email_preview = True
    return response


@permission_required_403(SEND)
@require_POST
def test(request, pk):
    mailing, t = _draft(pk), words(page_language())
    _apply(mailing, request.POST)
    language = request.POST.get("look") if request.POST.get("look") in ("ar", "en") else page_language()
    trouble = [p for p in services.problems(mailing, services.audience(mailing)) if p[0] in ("course", "closed", "no_due", "words")]
    if trouble:
        ok, text = False, _explain(t, *trouble[0])
    elif ratelimit.hit(f"mailing:test:{request.user.pk}", TESTS):
        ok, text = False, t["test_often"]
    else:
        email = OutboundEmail.objects.get(pk=services.send_test(mailing, request.user, language).pk)
        ok = email.status not in ("failed", "blocked", "cancelled")
        text = t["test_failed"].replace("{error}", t[f"st_{email.status}"]) if not ok else t["test_done" if email.status == "accepted" else "test_queued"].replace("{email}", request.user.email)
    if request.headers.get("X-Requested-With") == "fetch":
        return JsonResponse({"ok": ok, "text": text})
    (messages.success if ok else messages.error)(request, text)
    return redirect("mailings:page", pk)


@permission_required_403(SEND)
@require_POST
def send(request, pk):
    t, data = words(page_language()), request.POST
    wanted, when = int(data["count"]) if data.get("count", "").isdigit() else -1, None
    try:
        if wanted >= services.TYPE_THE_NUMBER_FROM and data.get("typed", "").strip() != str(wanted):
            raise services.MailingError("number")
        if data.get("when") == "later":
            try:
                when = timezone.make_aware(datetime.datetime.fromisoformat(data.get("at", "")))
            except ValueError:
                raise services.MailingError("past") from None
        mailing = services.confirm(pk, request.user, count=wanted, when=when, request=request)
    except Mailing.DoesNotExist as exc:
        raise Http404 from exc
    except services.MailingError as exc:
        messages.error(request, _explain(t, exc.code, exc.values))
        return redirect("mailings:page", pk)
    messages.success(request, t["scheduled_at"].replace("{when}", _when(mailing.scheduled_for)) if when else t["confirmed"])
    return redirect("mailings:page", pk)


@permission_required_403(SEND)
@require_POST
def unschedule(request, pk):
    t = words(page_language())
    get_object_or_404(Mailing, pk=pk)
    try:
        services.back_to_draft(pk, request.user, request)
        messages.success(request, t["unscheduled"])
    except services.MailingError as exc:
        messages.error(request, _explain(t, exc.code, exc.values))
    return redirect("mailings:page", pk)


@permission_required_403(SEND)
@require_POST
def retry(request, pk):
    n = services.retry(get_object_or_404(Mailing, pk=pk, status=Mailing.Status.SENT), request.user, request)
    messages.success(request, words(page_language())["retried"].replace("{n}", str(n)))
    return redirect("mailings:page", pk)


@permission_required_403(SEND)
@require_POST
def delete(request, pk):
    _draft(pk).delete()
    messages.success(request, words(page_language())["deleted"])
    return redirect("mailings:index")
