from django.urls import path

from apps.campaigns import views as campaign_views

from . import views

app_name = "manage"

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("audit/", views.audit_log, name="audit_log"),
    path("email-provider/", campaign_views.provider_status, name="provider_status"),
]
