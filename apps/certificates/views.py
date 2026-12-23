from django import forms
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.cache import cache
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.translation import gettext as _
from django.utils.translation import gettext_lazy
from django.views.decorators.http import require_POST

from apps.accounts.roles import permission_required_403
from apps.core.audit import client_ip

from . import pdf, services
from .models import Certificate, normalise_code

VERIFY_LIMIT = (60, 600)  # lookups per IP per 10 minutes


def _verify_rate_limited(request):
    key = f"verify:ip:{client_ip(request) or 'unknown'}"
    count, window = VERIFY_LIMIT
    if cache.add(key, 1, window):
        return False
    try:
        return cache.incr(key) > count
    except ValueError:
        return False


def _noindex(response):
    response["X-Robots-Tag"] = "noindex, nofollow"
    return response


def verify(request, code=None):
    """Public page. Shows only what a verifier needs: status, name, program and dates — no score, no email."""
    if code is None:
        code = request.GET.get("code", "")
        if not code:
            return _noindex(render(request, "certificates/verify.html", {"searched": False}))
    normalised = normalise_code(code)
    if normalised and normalised != code:
        return redirect("certificates:verify", code=normalised)
    if _verify_rate_limited(request):
        return _noindex(render(request, "certificates/verify.html", {"searched": True, "limited": True}, status=429))
    cert = Certificate.objects.select_related("replaced_by").filter(code=normalised).first() if normalised else None
    status = 200 if cert else 404
    return _noindex(render(request, "certificates/verify.html", {"searched": True, "cert": cert, "code": code}, status=status))


def _pdf_response(cert, inline=False):
    response = HttpResponse(pdf.render(cert), content_type="application/pdf")
    disposition = "inline" if inline else "attachment"
    response["Content-Disposition"] = f'{disposition}; filename="certificate-{cert.code}.pdf"'
    response["Cache-Control"] = "private, no-store"
    return response


@login_required
def download(request, code):
    cert = get_object_or_404(Certificate, code=code)
    if cert.user_id != request.user.pk and not request.user.has_perm("certificates.view_certificate"):
        raise Http404  # do not reveal that the code exists
    if not cert.is_valid and cert.user_id == request.user.pk:
        raise Http404
    return _pdf_response(cert, inline=request.GET.get("inline") == "1")


@login_required
def mine(request):
    certs = Certificate.objects.filter(user=request.user, status=Certificate.Status.VALID).select_related("program")
    return render(request, "certificates/mine.html", {"certificates": certs})


# --- Management ---------------------------------------------------------------------------------

class ReasonForm(forms.Form):
    reason = forms.CharField(label=gettext_lazy("Reason"), max_length=300, widget=forms.Textarea(attrs={"rows": 3}))


@permission_required_403("certificates.view_certificate")
def manage_list(request):
    qs = Certificate.objects.select_related("program", "user")
    q = request.GET.get("q", "").strip()
    status = request.GET.get("status", "")
    if q:
        code = normalise_code(q)
        qs = qs.filter(Q(holder_name__icontains=q) | Q(user__email__icontains=q) | Q(code=code or q))
    if status in Certificate.Status.values:
        qs = qs.filter(status=status)
    page = Paginator(qs, 25).get_page(request.GET.get("page"))
    return render(request, "certificates/manage_list.html", {
        "page": page, "q": q, "status": status, "statuses": Certificate.Status.choices,
        "counts": {
            "valid": Certificate.objects.filter(status=Certificate.Status.VALID).count(),
            "revoked": Certificate.objects.filter(status=Certificate.Status.REVOKED).count(),
        },
    })


@permission_required_403("certificates.view_certificate")
def manage_detail(request, code):
    cert = get_object_or_404(Certificate.objects.select_related("program", "user", "replaced_by", "revoked_by"), code=code)
    return render(request, "certificates/manage_detail.html", {
        "cert": cert, "events": cert.events.select_related("actor"),
        "replaces": Certificate.objects.filter(replaced_by=cert).first(),
        "form": ReasonForm(),
    })


@permission_required_403("certificates.view_certificate")
def manage_pdf(request, code):
    return _pdf_response(get_object_or_404(Certificate, code=code), inline=True)


@require_POST
@permission_required_403("certificates.revoke_certificate")
def manage_revoke(request, code):
    cert = get_object_or_404(Certificate, code=code)
    form = ReasonForm(request.POST)
    if not form.is_valid():
        messages.error(request, _("Please give a reason."))
    elif not cert.is_valid:
        messages.info(request, _("This certificate is already revoked."))
    else:
        services.revoke(cert, actor=request.user, reason=form.cleaned_data["reason"], request=request)
        messages.success(request, _("Certificate revoked. The verification page now shows it as revoked."))
    return redirect("certificates_manage:detail", code=cert.code)


@require_POST
@permission_required_403("certificates.issue_certificate", "certificates.revoke_certificate")
def manage_reissue(request, code):
    cert = get_object_or_404(Certificate, code=code)
    form = ReasonForm(request.POST)
    if not form.is_valid():
        messages.error(request, _("Please give a reason."))
        return redirect("certificates_manage:detail", code=cert.code)
    if not cert.is_valid:
        raise PermissionDenied
    new = services.reissue(cert, actor=request.user, reason=form.cleaned_data["reason"], request=request)
    messages.success(request, _("New certificate issued. The previous one is revoked and points to it."))
    return redirect("certificates_manage:detail", code=new.code)
