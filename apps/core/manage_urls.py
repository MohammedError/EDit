from django.urls import path

from apps.outbox import views as outbox_views

from . import views

app_name = "manage"

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("audit/", views.audit_log, name="audit_log"),
    path("email-provider/", outbox_views.provider_status, name="provider_status"),
]
