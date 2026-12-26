"""Light, dark or the device's own setting.

The choice is written into the page by the server (`<html data-theme>` and the color-scheme meta), so the right colours
are there from the first paint and no script decides them. Stylesheets resolve every colour through `color-scheme` and
`light-dark()` (static/studio/tokens.css). A signed in person's choice is kept on their account, so it follows them to
another device; before signing in it is kept in a cookie.
"""
from django.conf import settings
from django.http import HttpResponseNotAllowed, JsonResponse
from django.shortcuts import redirect
from django.utils.http import url_has_allowed_host_and_scheme

THEMES = ("system", "light", "dark")
COOKIE = "academy_theme"
SCHEME = {"system": "light dark", "light": "light", "dark": "dark"}


def chosen(request):
    user = getattr(request, "user", None)
    if user is not None and user.is_authenticated and getattr(user, "theme", "") in THEMES:
        return user.theme  # the account decides, "the device itself" included, on every device
    found = request.COOKIES.get(COOKIE, "")
    return found if found in THEMES else "system"


def theme(request):
    """Template context: the theme on the html element and the matching color-scheme meta."""
    picked = chosen(request)
    return {"THEME": picked, "THEME_SCHEME": SCHEME[picked]}


def set_theme(request):
    """Keep the choice (account and cookie). A script switching in place asks for JSON; a plain form is redirected."""
    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])
    picked = request.POST.get("theme", "")
    if picked not in THEMES:
        picked = "system"
    if request.user.is_authenticated and request.user.theme != picked:
        request.user.theme = picked
        request.user.save(update_fields=["theme"])
    if request.headers.get("Accept", "").startswith("application/json"):
        response = JsonResponse({"theme": picked})
    else:
        next_url = request.POST.get("next") or "/"
        if not url_has_allowed_host_and_scheme(next_url, {request.get_host()}, require_https=request.is_secure()):
            next_url = "/"
        response = redirect(next_url)
    response.set_cookie(COOKIE, picked, max_age=settings.LANGUAGE_COOKIE_AGE, samesite="Lax",
                        secure=getattr(settings, "LANGUAGE_COOKIE_SECURE", False), httponly=True)
    return response


def set_sound(request):
    """The unveiling's sound, on or off, kept on the account (it is off until the person turns it on)."""
    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])
    if not request.user.is_authenticated:
        return redirect("login")
    wanted = request.POST.get("sound") == "on"
    if request.user.celebration_sound != wanted:
        request.user.celebration_sound = wanted
        request.user.save(update_fields=["celebration_sound"])
    if request.headers.get("Accept", "").startswith("application/json"):
        return JsonResponse({"sound": wanted})
    return redirect("account")
