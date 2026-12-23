"""The public page that says whether a certificate is genuine. No sign-in. It shows the name, course and date printed on the
certificate and its status, and nothing else about the person."""

from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.utils import timezone
from django.utils.formats import date_format
from django.views.decorators.http import require_GET

from apps.core import ratelimit
from apps.core.audit import client_ip

from . import certificates
from .models import CourseCertificate
from .strings import strings
from .views import page_language

LOOKUPS = ratelimit.Limit(60, 600)


def _page(request, status=200, **extra) -> HttpResponse:
    t = strings(page_language())
    if extra.get("missing"):
        extra["missing_line"] = t["check_missing"].replace("{number}", extra["typed"])
    response = render(request, "courses/check.html", {"t": t, **extra}, status=status)
    response["X-Robots-Tag"] = "noindex, nofollow"
    return response


@require_GET
def form(request):
    typed = request.GET.get("number", "")
    if not typed.strip():
        return _page(request)
    number = certificates.tidy_number(typed)
    return redirect("check:certificate", number=number) if number else _page(request, 404, typed=typed[:40], missing=True)


@require_GET
def certificate(request, number):
    tidy = certificates.tidy_number(number)
    if tidy and tidy != number:
        return redirect("check:certificate", number=tidy)
    if ratelimit.hit(f"check:{ratelimit.digest(client_ip(request) or '-', 'certificate-check')}", LOOKUPS):
        return _page(request, 429, typed=number[:40], limited=True)
    found = CourseCertificate.objects.select_related("replaced_by").filter(public_id=tidy).first() if tidy else None
    if found is None:
        return _page(request, 404, typed=number[:40], missing=True)
    return _page(request, found=found, valid=found.status == CourseCertificate.Status.VALID,
                 day=date_format(timezone.localtime(found.completed_at), "j F Y"),
                 issued=date_format(timezone.localtime(found.issued_at), "j F Y"))
