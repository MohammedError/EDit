"""API-only URLs, for an instance exposed to the internet (for example through a Cloudflare Tunnel).

Run with DJANGO_ROOT_URLCONF=config.urls_api: administration, sign-in pages and the Django admin do not exist on
that instance, so publishing it exposes only the employee API. Errors are JSON too: the HTML error pages link to
routes that do not exist here.
"""

from django.http import JsonResponse
from django.urls import include, path

from apps.core import views as core_views


def not_found(request, exception=None):
    return JsonResponse({"error": "not_found"}, status=404)


def server_error(request):
    return JsonResponse({"error": "server_error"}, status=500)


handler404 = not_found
handler500 = server_error

urlpatterns = [
    path("healthz", core_views.healthz, name="healthz"),
    path("api/v1/", include("apps.awareness.api_urls")),
]
