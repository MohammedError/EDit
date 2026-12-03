from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import include, path

from apps.core import views as core_views

urlpatterns = [
    path("", core_views.home, name="home"),
    path("healthz", core_views.healthz, name="healthz"),
    path("language/", core_views.set_language, name="set_language"),
    path(
        "accounts/login/",
        auth_views.LoginView.as_view(redirect_authenticated_user=True),
        name="login",
    ),
    path("accounts/logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("manage/", include("apps.core.manage_urls")),
    path("manage/employees/", include("apps.people.urls")),
    path("manage/campaigns/", include("apps.campaigns.urls")),
    # Provider delivery / bounce webhooks (django-anymail, protected by ANYMAIL_WEBHOOK_SECRET).
    path("webhooks/email/", include("anymail.urls")),
    # Low-level Django admin: system administrators only.
    path("system-admin/", admin.site.urls),
]
