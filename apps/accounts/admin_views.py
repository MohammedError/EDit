"""The Administrator's own pages: sign-in with the username, the activation link, and recovery with a code."""

from django.contrib.auth import authenticate, login
from django.http import HttpResponseNotAllowed
from django.shortcuts import redirect, render
from django.views.decorators.cache import never_cache

from apps.core.audit import client_ip

from . import administrator


def _private(response):
    # The link's token never leaves for another site in a Referer header. Not "no-referrer": with it browsers send the
    # form with "Origin: null", which Django's CSRF check rightly refuses (the activation failed this way on 2026-12-23).
    response["Referrer-Policy"] = "same-origin"
    response["Cache-Control"] = "no-store"
    return response


@never_cache
def sign_in(request):
    if request.user.is_authenticated and request.user.is_superuser:
        return redirect("home")
    problem = locked = False
    username = ""
    if request.method == "POST":
        username = (request.POST.get("username") or "").strip()
        user = authenticate(request, username=username, password=request.POST.get("password") or "")
        locked = bool(getattr(request, "axes_locked_out", False))
        if user is not None and user.is_superuser:
            login(request, user, backend="apps.accounts.backends.AdministratorBackend")
            return redirect("home")
        problem = True
    return _private(render(request, "accounts/administrator/sign_in.html", {
        "problem": problem, "locked": locked, "username": username, "done": request.GET.get("done", "")}, status=200))


@never_cache
def activate(request, token):
    state, link = administrator.check(token)
    if request.method == "GET":
        return _private(render(request, "accounts/administrator/activate.html", {"state": state, "link": link}))
    if request.method != "POST":
        return HttpResponseNotAllowed(["GET", "POST"])
    user, errors = administrator.complete(
        token, username=request.POST.get("username"), password=request.POST.get("password") or "",
        password_again=request.POST.get("password_again") or "", ip=client_ip(request) or "")
    if user is None:
        status = 400 if errors and errors[0] in ("invalid", "used", "expired", "limited") else 200
        return _private(render(request, "accounts/administrator/activate.html", {
            "state": errors[0] if status == 400 else state, "link": link, "errors": errors,
            "username": request.POST.get("username", "")}, status=status))
    from django.urls import reverse

    return redirect(reverse("admin_sign_in") + "?done=" + ("activated" if link.purpose == "activate" else "reset"))


@never_cache
def recover(request):
    if request.method == "POST":
        administrator.request_recovery(request.POST.get("identifier"), client_ip(request) or "")
        return redirect("admin_recover_sent")
    return _private(render(request, "accounts/administrator/recover.html", {}))


@never_cache
def recover_sent(request):
    """Where the recovery code is typed with the new password."""
    errors = []
    if request.method == "POST":
        user, errors = administrator.complete_code(
            request.POST.get("code"), password=request.POST.get("password") or "",
            password_again=request.POST.get("password_again") or "", ip=client_ip(request) or "")
        if user is not None:
            from django.urls import reverse

            return redirect(reverse("admin_sign_in") + "?done=reset")
    code_wrong = bool(errors) and errors[0] in ("wrong", "limited")
    return _private(render(request, "accounts/administrator/recover_sent.html", {"errors": errors, "code_wrong": code_wrong},
                           status=400 if errors else 200))
