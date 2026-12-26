"""Health check only, for the API-only instance of the retired Pause stack (docker-compose.prod.yml, service "api").

The awareness API it once published is gone, so this URL configuration answers /healthz and nothing else.
Administration, sign-in pages and the Django admin do not exist here. Errors are JSON: the HTML error pages link to
routes that do not exist here.
"""

from django.http import JsonResponse
from django.urls import path

from apps.core import views as core_views


def not_found(request, exception=None):
    return JsonResponse({"error": "not_found"}, status=404)


def server_error(request):
    return JsonResponse({"error": "server_error"}, status=500)


handler404 = not_found
handler500 = server_error

urlpatterns = [
    path("healthz", core_views.healthz, name="healthz"),
]
