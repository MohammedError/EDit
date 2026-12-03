from django import forms
from django.contrib.auth import login
from django.http import HttpResponseNotAllowed
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.utils.translation import gettext_lazy as _

from apps.core import audit
from apps.core.audit import client_ip

from . import magic_link
from .tasks import request_sign_in_link


class EmailForm(forms.Form):
    email = forms.EmailField(label=_("Work email"), max_length=254)


def _safe_next(request, value):
    if value and url_has_allowed_host_and_scheme(value, {request.get_host()}, require_https=request.is_secure()):
        return value
    return ""


def sign_in(request):
    if request.user.is_authenticated:
        return redirect("home")
    form = EmailForm(request.POST or None)
    next_url = _safe_next(request, request.POST.get("next") or request.GET.get("next", ""))
    if request.method == "POST" and form.is_valid():
        request_sign_in_link.delay(form.cleaned_data["email"], client_ip(request) or "", next_url)
        request.session["sign_in_email"] = form.cleaned_data["email"]
        return redirect("sign_in_sent")
    return render(request, "accounts/sign_in.html", {"form": form, "next": next_url})


def sign_in_sent(request):
    return render(request, "accounts/sign_in_sent.html", {"email": request.session.get("sign_in_email", "")})


def magic_link_view(request, token):
    if request.method == "GET":
        # Never consume on GET: mail security scanners pre-open links.
        return render(request, "accounts/magic_link.html", {"valid": magic_link.token_is_valid(token)})
    if request.method != "POST":
        return HttpResponseNotAllowed(["GET", "POST"])
    user, next_url = magic_link.consume(token)
    if user is None:
        return render(request, "accounts/magic_link.html", {"valid": False}, status=400)
    login(request, user, backend="django.contrib.auth.backends.ModelBackend")
    audit.record("auth.magic_link_login", request=request, actor=user)
    return redirect(_safe_next(request, next_url) or "home")
