import ipaddress

from django.conf import settings
from django.utils import translation

CSP = (
    "default-src 'self'; img-src 'self' data:; style-src 'self'; script-src 'self'; "
    "font-src 'self'; frame-src 'self'; frame-ancestors 'none'; form-action 'self'; base-uri 'self'; "
    "object-src 'none'"
)
# Email previews contain inline styles by design (email clients require them) and are framed by our own page.


class TrustedProxyMiddleware:
    """Find the real client IP behind trusted proxies, so audit logs, rate limits and django-axes agree on it.

    CLIENT_IP_HEADER (e.g. CF-Connecting-IP): the edge overwrites this header with the client address. Used first,
    only where every request arrives through that edge (the API-only instance that only cloudflared can reach).

    TRUSTED_PROXY_COUNT: each trusted proxy appends the address it received the request from to X-Forwarded-For,
    so the client is the Nth entry from the right. Entries further left were supplied by the client and are ignored
    (they are spoofable). With 0 (the default) and no header, REMOTE_ADDR is used as is. Runs first.
    """

    def __init__(self, get_response):
        self.get_response = get_response
        self.count = int(getattr(settings, "TRUSTED_PROXY_COUNT", 0) or 0)
        header = (getattr(settings, "CLIENT_IP_HEADER", "") or "").strip()
        self.header = "HTTP_" + header.upper().replace("-", "_") if header else ""

    def __call__(self, request):
        edge_ip = _valid_ip(request.META.get(self.header, "")) if self.header else None
        if edge_ip:
            request.META["REMOTE_ADDR"] = edge_ip
        elif self.count > 0:
            hops = [h.strip() for h in request.META.get("HTTP_X_FORWARDED_FOR", "").split(",") if h.strip()]
            if len(hops) >= self.count:
                request.META["REMOTE_ADDR"] = hops[-self.count]
        return self.get_response(request)


def _valid_ip(value):
    try:
        return str(ipaddress.ip_address(value.strip()))
    except ValueError:
        return None


class UserLanguageMiddleware:
    """Activate the language explicitly chosen by the user (cookie), falling back to their saved preference."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        supported = {code for code, _ in settings.LANGUAGES}
        cookie_lang = request.COOKIES.get(settings.LANGUAGE_COOKIE_NAME)
        user = getattr(request, "user", None)
        if cookie_lang not in supported and user is not None and user.is_authenticated:
            if user.preferred_language in supported:
                translation.activate(user.preferred_language)
                request.LANGUAGE_CODE = user.preferred_language
        return self.get_response(request)


class SecurityHeadersMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        response.setdefault("Content-Security-Policy", CSP)
        response.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
        if request.user.is_authenticated if hasattr(request, "user") else False:
            response.setdefault("Cache-Control", "no-store")
        return response


class ConsoleFocusMiddleware:
    """With CONSOLE_FOCUS on, the management pages that are no longer offered lead back to the console when opened
    (GET or HEAD). Their actions and data stay as they are, so nothing behind them breaks; the Django admin is untouched."""

    HIDDEN = ("/manage/",)

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        from django.conf import settings
        from django.shortcuts import redirect

        if (settings.CONSOLE_FOCUS and request.method in ("GET", "HEAD") and request.path.startswith(self.HIDDEN)
                and request.user.is_authenticated):
            return redirect("studio:courses")
        return self.get_response(request)
