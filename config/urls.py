from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import include, path

from apps.accounts import views as account_views
from apps.accounts import admin_views as admin_account_views
from apps.core import theme as core_theme
from apps.core import views as core_views
from apps.outbox import views as outbox_views
from apps.people import views as people_views

urlpatterns = [
    path("", core_views.home, name="home"),
    path("healthz", core_views.healthz, name="healthz"),
    path("language/", core_views.set_language, name="set_language"),
    path("theme/", core_theme.set_theme, name="set_theme"),
    path("sound/", core_theme.set_sound, name="set_sound"),
    path("accounts/login/", account_views.SignInView.as_view(), name="login"),
    path("accounts/logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("account/", account_views.account, name="account"),
    path("portraits/<uuid:pk>/<str:size>/", people_views.portrait, name="portrait"),
    path("sign-in/", account_views.sign_in, name="sign_in"),
    path("sign-in/sent/", account_views.sign_in_sent, name="sign_in_sent"),
    path("sign-in/link/<str:token>/", account_views.magic_link_view, name="magic_link"),
    path("sign-up/", account_views.sign_up, name="sign_up"),
    path("sign-up/sent/", account_views.sign_up_sent, name="sign_up_sent"),
    path("sign-up/verify/<str:token>/", account_views.verify_email, name="verify_email"),
    # The Administrator's own way in (username, not email), separate from the employee pages.
    path("administrator/sign-in/", admin_account_views.sign_in, name="admin_sign_in"),
    path("administrator/activate/<str:token>/", admin_account_views.activate, name="admin_activate"),
    path("administrator/recover/", admin_account_views.recover, name="admin_recover"),
    path("administrator/recover/sent/", admin_account_views.recover_sent, name="admin_recover_sent"),
    path("password/", account_views.password_reset, name="password_reset"),
    path("password/sent/", account_views.password_reset_sent, name="password_reset_sent"),
    path("password/new/<str:uidb64>/<str:token>/", account_views.password_reset_confirm, name="password_reset_confirm"),
    path("", include("apps.learning.urls")),
    path("", include("apps.certificates.urls")),
    path("manage/", include("apps.core.manage_urls")),
    path("manage/certificates/", include("apps.certificates.manage_urls")),
    path("manage/learning/", include("apps.learning.manage_urls")),
    path("manage/employees/", include("apps.people.urls")),
    path("manage/awareness/", include("apps.awareness.manage_urls")),
    # The Studio: where course authors write courses. Not routed on the public API instance.
    path("studio/", include("apps.courses.urls")),
    # Where employees take published courses.
    path("learn/", include("apps.courses.learn_urls")),
    path("check/", include("apps.courses.check_urls")),
    path("manage/courses/", include("apps.courses.results_urls")),
    path("manage/training/", include("apps.courses.training_urls")),
    # Employee awareness API (cross-site JSON for the GitHub Pages frontend).
    path("api/v1/", include("apps.awareness.api_urls")),
    # Postal delivery reports. Reachable only on the private Docker network: the public API instance does not route it.
    path("webhooks/postal/", outbox_views.postal_webhook, name="postal_webhook"),
    path("manage/email-log/", outbox_views.email_log, name="email_log"),
    # Low-level Django admin: system administrators only.
    path("system-admin/", admin.site.urls),
]
