"""Broadcasts to a list of addresses: writing, the list, previews, a test copy, confirming and what became of each email.
The Administrator alone sees and does any of it."""

from functools import wraps

from django.conf import settings
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.formats import date_format
from django.views.decorators.clickjacking import xframe_options_sameorigin
from django.views.decorators.http import require_GET, require_POST

from apps.core import ratelimit
from apps.courses import mail
from apps.courses.strings import count
from apps.courses.views import page_language

from . import broadcasts
from .copy import words
from .models import Broadcast
from .welcome import WELCOME

TESTS = ratelimit.Limit(10, 3600)
FIELDS = ("title", "subject_ar", "subject_en", "preheader_ar", "preheader_en", "heading_ar", "heading_en", "body_ar", "body_en",
          "button_ar", "button_en")


def administrator(view):
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect(f"{reverse('login')}?next={request.path}")
        if not request.user.is_superuser:
            raise PermissionDenied
        return view(request, *args, **kwargs)
    return wrapper


def _page(request, template, **extra):
    return render(request, template, {"t": words(page_language()), "ui_language": page_language(), **extra})


def _explain(t, code, values=None):
    text = t.get(f"bc_problem_{code}", code)
    for k, v in (values or {}).items():
        text = text.replace("{" + k + "}", str(v))
    return text


def _when(value):
    return date_format(timezone.localtime(value), "j F Y")


@administrator
@require_GET
def index(request):
    t = words(page_language())
    rows = []
    for b in Broadcast.objects.all()[:100]:
        rows.append({"b": b, "people": count(t["bc_count"], b.addresses.count()), "status": t["bc_paused"] if b.paused_at else t[f"bc_status_{b.status}"],
                     "when": t["bc_sent_on"].replace("{date}", _when(b.confirmed_at)) if b.confirmed_at else "",
                     "url": reverse("mailings:broadcast" if b.status == Broadcast.Status.DRAFT else "mailings:broadcast_status", args=[b.pk])})
    return _page(request, "mailings/broadcasts/index.html", rows=rows)


@administrator
@require_POST
def create(request):
    if request.POST.get("start") == "welcome":
        broadcast = Broadcast.objects.create(created_by=request.user, **WELCOME)
    else:
        broadcast = Broadcast.objects.create(created_by=request.user, title=words(page_language())["bc_new"])
    return redirect("mailings:broadcast", pk=broadcast.pk)


def _draft(request, pk):
    broadcast = get_object_or_404(Broadcast, pk=pk)
    if broadcast.status != Broadcast.Status.DRAFT:
        return None, redirect("mailings:broadcast_status", pk=pk)
    return broadcast, None


@administrator
def edit(request, pk):
    broadcast, away = _draft(request, pk)
    if away:
        return away
    t = words(page_language())
    if request.method == "POST":
        for name in FIELDS:
            value = request.POST.get(name, "")
            setattr(broadcast, name, value.replace("\r\n", "\n")[: Broadcast._meta.get_field(name).max_length])
        if request.POST.get("language") in Broadcast.Language.values:
            broadcast.language = request.POST["language"]
        if request.POST.get("action") in Broadcast.Action.values:
            broadcast.action = request.POST["action"]
        broadcast.title = broadcast.title.strip() or t["bc_new"]
        broadcast.save()
        messages.success(request, t["bc_saved"])
        return redirect("mailings:broadcast", pk=pk)
    found = request.session.pop(f"broadcast-read-{pk}", None)
    rows = list(broadcast.addresses.all()[:2000])
    return _page(request, "mailings/broadcasts/edit.html", b=broadcast, rows=rows, total=count(t["bc_count"], len(rows)), n=len(rows),
                 found=found, problems=[_explain(t, code) for code in broadcasts.problems(broadcast)],
                 quota=t["bc_quota"].replace("{limit}", str(settings.BROADCAST_DAILY_LIMIT)).replace("{free}", str(broadcasts.quota_free())),
                 languages=broadcast.languages())


@administrator
@require_POST
def addresses(request, pk):
    broadcast, away = _draft(request, pk)
    if away:
        return away
    t = words(page_language())
    found = broadcasts.read(request.POST.get("text", ""), request.FILES.get("file"))
    try:
        added, already = broadcasts.add(broadcast, found, request.user, request=request)
    except broadcasts.BroadcastError as exc:
        messages.error(request, _explain(t, exc.code, exc.values))
        return redirect(f"{reverse('mailings:broadcast', args=[pk])}#people")
    request.session[f"broadcast-read-{pk}"] = {
        "added": t["bc_added"].replace("{n}", str(added)), "already": t["bc_already"].replace("{n}", str(already)) if already else "",
        "repeated": t["bc_repeated"].replace("{n}", str(found["repeated"])) if found["repeated"] else "", "invalid": found["invalid"][:50]}
    return redirect(f"{reverse('mailings:broadcast', args=[pk])}#people")


@administrator
@require_POST
def remove(request, pk):
    broadcast, away = _draft(request, pk)
    if away:
        return away
    ids = [int(x) for x in request.POST.getlist("row") if x.isdigit()]
    broadcasts.remove(broadcast, ids, request.user, request=request)
    return redirect(f"{reverse('mailings:broadcast', args=[pk])}#people")


@administrator
@require_GET
@xframe_options_sameorigin
def look(request, pk):
    """The message as it arrives, for the preview frames. A name is shown only if the list has one."""
    broadcast = get_object_or_404(Broadcast, pk=pk)
    first = broadcast.addresses.exclude(name="").first()
    rendered, _ = mail.broadcast_message(broadcast, broadcast.languages(), name=first.name if first else "", url=broadcasts.action_url(broadcast))
    html = rendered.html.replace(f"cid:{mail.LOGO}", "/static/studio/brand/email-logo.png")
    response = HttpResponse(html)
    response.email_preview = True  # our own editor frames it: the email preview policy allows that and nothing else
    return response


@administrator
@require_POST
def test(request, pk):
    broadcast = get_object_or_404(Broadcast, pk=pk)
    t = words(page_language())
    if ratelimit.hit(f"broadcast:test:{request.user.pk}", TESTS):
        messages.error(request, t["bc_test_wait"])
    else:
        broadcasts.test(broadcast, request.user, broadcast.language)  # one copy, exactly as recipients will get it
        messages.success(request, t["bc_test_sent"])
    return redirect("mailings:broadcast" if broadcast.status == Broadcast.Status.DRAFT else "mailings:broadcast_status", pk=pk)


@administrator
@require_POST
def confirm(request, pk):
    t = words(page_language())
    try:
        number = int(request.POST.get("count", "-1"))
    except ValueError:
        number = -1
    try:
        broadcasts.confirm(pk, request.user, count=number, request=request)
    except broadcasts.BroadcastError as exc:
        messages.error(request, _explain(t, exc.code, exc.values))
        return redirect(f"{reverse('mailings:broadcast', args=[pk])}#send")
    return redirect("mailings:broadcast_status", pk=pk)


@administrator
@require_GET
def status(request, pk):
    broadcast = get_object_or_404(Broadcast, pk=pk)
    if broadcast.status == Broadcast.Status.DRAFT:
        return redirect("mailings:broadcast", pk=pk)
    broadcasts.settle(broadcast)
    broadcast.refresh_from_db()
    t = words(page_language())
    tally = broadcasts.tally(broadcast)
    shown = [(t[f"bc_st_{k}"], v, k) for k, v in tally.items() if v]
    rows = []
    for row in broadcast.addresses.select_related("outbound")[:2000]:
        email = row.outbound
        key = "not_queued" if email is None else ("quota" if email.status == "queued" and email.last_error == "quota" else
                                                   "paused" if email.status == "queued" and email.last_error == "paused" else
                                                   "waiting" if email.status == "queued" else email.status)
        rows.append({"email": row.email, "name": row.name, "state": t.get(f"bc_st_{key}", key), "key": key})
    total = sum(tally.values())
    done = tally["accepted"] + tally["delivered"]
    bad = tally["failed"] + tally["blocked"] + tally["bounced"]
    # Drawing values for the SVG, as plain strings: the page's number formatting would write 100,0 in Arabic.
    share = lambda n: f"{100 * n / total:.2f}" if total else "0"
    ring = {"done": share(done), "bad": share(bad) if bad else "",
            "count": done, "of": t["bc_of"].replace("{n}", str(total)),
            "label": f'{t["bc_st_accepted"]} {done} {t["bc_of"].replace("{n}", str(total))}'}
    return _page(request, "mailings/broadcasts/status.html", b=broadcast, shown=shown, rows=rows, ring=ring,
                 state=t["bc_paused"] if broadcast.paused_at else t[f"bc_status_{broadcast.status}"],
                 when=t["bc_sent_on"].replace("{date}", _when(broadcast.confirmed_at)) if broadcast.confirmed_at else "",
                 mendable=tally["failed"] + tally["blocked"])


@administrator
@require_POST
def act(request, pk):
    broadcast = get_object_or_404(Broadcast, pk=pk)
    t = words(page_language())
    action = request.POST.get("action")
    try:
        if action == "pause":
            broadcasts.pause(broadcast, request.user, request=request)
        elif action == "resume":
            broadcasts.resume(broadcast, request.user, request=request)
        elif action == "retry":
            n = broadcasts.retry_failed(broadcast, request.user, request=request)
            messages.success(request, t["bc_retried"].replace("{n}", str(n)))
        elif action == "delete" and broadcast.status == Broadcast.Status.DRAFT:
            broadcast.delete()
            messages.success(request, t["bc_deleted"])
            return redirect("mailings:broadcasts")
    except broadcasts.BroadcastError as exc:
        messages.error(request, _explain(t, exc.code, exc.values))
    return redirect("mailings:broadcast_status", pk=pk)
