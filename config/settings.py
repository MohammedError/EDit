"""EVE'S ARTS Academy settings. All secrets and environment-specific values come from env vars."""

import json
import os
from datetime import timedelta
from pathlib import Path
from urllib.parse import unquote, urlparse

from django.core.exceptions import ImproperlyConfigured
from django.utils.translation import gettext_lazy as _

BASE_DIR = Path(__file__).resolve().parent.parent


def env(name, default=None):
    return os.environ.get(name, default)


def env_bool(name, default=False):
    value = os.environ.get(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def env_list(name, default=""):
    return [item.strip() for item in os.environ.get(name, default).split(",") if item.strip()]


def parse_database_url(url):
    parsed = urlparse(url)
    if parsed.scheme == "sqlite":
        # Local tooling only (makemigrations, quick test runs). CI, staging and production use PostgreSQL.
        if not DEBUG:
            raise ImproperlyConfigured("SQLite is only allowed with DJANGO_DEBUG=true")
        return {"ENGINE": "django.db.backends.sqlite3", "NAME": parsed.path.lstrip("/") or ":memory:"}
    if parsed.scheme not in {"postgres", "postgresql"}:
        raise ImproperlyConfigured("DATABASE_URL must be a postgres:// URL")
    return {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": parsed.path.lstrip("/"),
        "USER": unquote(parsed.username or ""),
        "PASSWORD": unquote(parsed.password or ""),
        "HOST": parsed.hostname or "",
        "PORT": str(parsed.port or 5432),
        "CONN_MAX_AGE": 60,
    }


DEBUG = env_bool("DJANGO_DEBUG", False)
SECRET_KEY = env("DJANGO_SECRET_KEY")
if not SECRET_KEY:
    raise ImproperlyConfigured("DJANGO_SECRET_KEY is required")
if not DEBUG and (SECRET_KEY.startswith("dev-") or len(SECRET_KEY) < 40) and SECRET_KEY != "build-only":
    raise ImproperlyConfigured("Use a strong, unique DJANGO_SECRET_KEY outside development")

ALLOWED_HOSTS = env_list("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1")
CSRF_TRUSTED_ORIGINS = env_list("DJANGO_CSRF_TRUSTED_ORIGINS", "")
SITE_URL = env("SITE_URL", "http://localhost:8000").rstrip("/")
COMPANY_NAME = env("COMPANY_NAME", "EVE'S ARTS")
# Official logo (PNG/JPG) for certificates. Empty = typographic wordmark. Never generated or guessed.
BRAND_LOGO_PATH = env("BRAND_LOGO_PATH", "")
# Number of reverse proxies in front of the app that append to X-Forwarded-For (Caddy in production = 1).
TRUSTED_PROXY_COUNT = int(env("TRUSTED_PROXY_COUNT", "0"))
# A header set by the edge that carries the client address, e.g. CF-Connecting-IP behind a Cloudflare Tunnel.
# Only set it where every request comes through that edge (the API-only instance reachable solely via cloudflared).
CLIENT_IP_HEADER = env("CLIENT_IP_HEADER", "").strip()

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "axes",
    "anymail",
    "corsheaders",
    "apps.core",
    "apps.accounts",
    "apps.people",
    "apps.learning",
    "apps.certificates",
    "apps.awareness",
    "apps.campaigns",  # keep last: roles are synced after this app migrates
]

MIDDLEWARE = [
    "apps.core.middleware.TrustedProxyMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.locale.LocaleMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "apps.core.middleware.UserLanguageMiddleware",
    "apps.core.middleware.LegacyPortalMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "apps.core.middleware.SecurityHeadersMiddleware",
    "axes.middleware.AxesMiddleware",
]
# config.urls_api serves only /api/v1/ and /healthz: use it for any instance reachable from the internet.
ROOT_URLCONF = env("DJANGO_ROOT_URLCONF", "config.urls")
if ROOT_URLCONF not in {"config.urls", "config.urls_api"}:
    raise ImproperlyConfigured("DJANGO_ROOT_URLCONF must be config.urls or config.urls_api")
# The API-only instance (published through the tunnel) answers /healthz and /api/v1/ only: no static files and
# no redirects from the retired portal's addresses.
if ROOT_URLCONF == "config.urls_api":
    MIDDLEWARE.remove("whitenoise.middleware.WhiteNoiseMiddleware")
    MIDDLEWARE.remove("apps.core.middleware.LegacyPortalMiddleware")
WSGI_APPLICATION = "config.wsgi.application"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "apps.core.context_processors.academy",
            ],
        },
    },
]

DATABASES = {"default": parse_database_url(env("DATABASE_URL", "postgres://academy:academy@localhost:5432/academy"))}
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
FORMS_URLFIELD_ASSUME_HTTPS = True

# ---- Authentication & security -----------------------------------------------------------
AUTH_USER_MODEL = "accounts.User"
AUTHENTICATION_BACKENDS = [
    "axes.backends.AxesStandaloneBackend",
    "django.contrib.auth.backends.ModelBackend",
]
PASSWORD_HASHERS = [
    "django.contrib.auth.hashers.Argon2PasswordHasher",
    "django.contrib.auth.hashers.PBKDF2PasswordHasher",
]
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator", "OPTIONS": {"min_length": 12}},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]
# The earlier employee learning portal (lessons, quizzes) is retired: its pages redirect to the awareness experience.
LEGACY_EMPLOYEE_PORTAL = env_bool("LEGACY_EMPLOYEE_PORTAL", False)
# Administrators sign in with a password at /accounts/login/. The earlier portal's employees used an email link.
LOGIN_URL = "sign_in" if LEGACY_EMPLOYEE_PORTAL else "login"
LOGIN_REDIRECT_URL = "home"
LOGOUT_REDIRECT_URL = LOGIN_URL

# Company-specific contact shown in lessons (e.g. where to report a suspicious email). Never invented in content.
ACADEMY_REPORT_CONTACT_AR = env("ACADEMY_REPORT_CONTACT_AR", "فريق تقنية المعلومات في الشركة")
ACADEMY_REPORT_CONTACT_EN = env("ACADEMY_REPORT_CONTACT_EN", "your company's IT team")

# ---- Employee awareness experience (frontend on GitHub Pages, API here) ------------------------------------
# Where employees take the experience (used in invitation emails). Never put personal data in this URL.
AWARENESS_FRONTEND_URL = env("AWARENESS_FRONTEND_URL", "http://localhost:8090/EDit/")
# The QR code on every certificate points here, with ?id=<certificate id>. It must stay stable for years, so it
# is the GitHub Pages verify page, which asks this API for the record.
CERTIFICATE_VERIFY_BASE_URL = env("CERTIFICATE_VERIFY_BASE_URL", "http://localhost:8090/EDit/verify/")
# Who employees should tell about a suspicious message or a mistake. Company-specific: set it, never invent it.
AWARENESS_REPORT_CONTACT_AR = env("AWARENESS_REPORT_CONTACT_AR", "فريق تقنية المعلومات")
AWARENESS_REPORT_CONTACT_EN = env("AWARENESS_REPORT_CONTACT_EN", "your IT team")
# Optional concrete channel shown in Scene 5 (for example an internal address or extension). Empty = not shown.
AWARENESS_REPORT_CHANNEL = env("AWARENESS_REPORT_CHANNEL", "")
# Per-IP ceilings for the public API. Generous on purpose: a whole office can share one public address and start
# at the same time. The strict limits are per email address (5 codes an hour, 60 s apart, 5 wrong tries per code).
AWARENESS_CODE_REQUESTS_PER_IP_HOUR = int(env("AWARENESS_CODE_REQUESTS_PER_IP_HOUR", "300"))
AWARENESS_CODE_CHECKS_PER_IP_10MIN = int(env("AWARENESS_CODE_CHECKS_PER_IP_10MIN", "300"))
AWARENESS_CERTIFICATE_LOOKUPS_PER_IP_10MIN = int(env("AWARENESS_CERTIFICATE_LOOKUPS_PER_IP_10MIN", "120"))

# CORS for the API only, exact origins (scheme://host[:port]), no credentials (the API uses bearer tokens).
CORS_ALLOWED_ORIGINS = env_list(
    "API_ALLOWED_ORIGINS", "http://localhost:8090,http://127.0.0.1:8090" if DEBUG else ""
)
CORS_URLS_REGEX = r"^/api/.*$"
CORS_ALLOW_METHODS = ("GET", "POST", "OPTIONS")
CORS_ALLOW_HEADERS = ("authorization", "content-type")
CORS_EXPOSE_HEADERS = ("content-disposition", "retry-after")
CORS_ALLOW_CREDENTIALS = False
CORS_PREFLIGHT_MAX_AGE = 600
for _origin in CORS_ALLOWED_ORIGINS:
    if not DEBUG and not _origin.startswith("https://"):
        raise ImproperlyConfigured("API_ALLOWED_ORIGINS must use https:// outside development")

AXES_FAILURE_LIMIT = 5
AXES_COOLOFF_TIME = timedelta(minutes=15)
AXES_LOCKOUT_PARAMETERS = [["username", "ip_address"]]
AXES_RESET_ON_SUCCESS = True
AXES_LOCKOUT_TEMPLATE = "registration/locked_out.html"
AXES_USERNAME_FORM_FIELD = "username"

SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
SESSION_COOKIE_AGE = 60 * 60 * 8
SESSION_EXPIRE_AT_BROWSER_CLOSE = False
CSRF_COOKIE_HTTPONLY = True
X_FRAME_OPTIONS = "DENY"
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = "same-origin"

if not DEBUG:
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SECURE_SSL_REDIRECT = env_bool("DJANGO_SECURE_SSL_REDIRECT", True)
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    LANGUAGE_COOKIE_SECURE = True
    SECURE_HSTS_SECONDS = int(env("DJANGO_HSTS_SECONDS", "31536000"))
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    # HSTS preload is a near-irreversible, domain-wide commitment owned by the company's IT, not this app.
    SECURE_HSTS_PRELOAD = env_bool("DJANGO_HSTS_PRELOAD", False)
    SILENCED_SYSTEM_CHECKS = []
    if not SECURE_HSTS_PRELOAD:
        SILENCED_SYSTEM_CHECKS.append("security.W021")
    if SECURE_HSTS_SECONDS == 0:
        # Only the admin console on https://localhost runs without HSTS (it would force HTTPS on every localhost
        # port); the internet-facing API keeps it.
        SILENCED_SYSTEM_CHECKS.append("security.W004")

DATA_UPLOAD_MAX_MEMORY_SIZE = 5 * 1024 * 1024
FILE_UPLOAD_MAX_MEMORY_SIZE = 5 * 1024 * 1024
IMPORT_MAX_FILE_BYTES = 5 * 1024 * 1024
IMPORT_MAX_ROWS = 20000

# ---- Internationalisation ---------------------------------------------------------------
LANGUAGE_CODE = "ar"
LANGUAGES = [("ar", _("Arabic")), ("en", _("English"))]
LOCALE_PATHS = [BASE_DIR / "locale"]
LANGUAGE_COOKIE_NAME = "academy_language"
LANGUAGE_COOKIE_AGE = 60 * 60 * 24 * 365
LANGUAGE_COOKIE_SAMESITE = "Lax"
USE_I18N = True
TIME_ZONE = env("TIME_ZONE", "Asia/Riyadh")
USE_TZ = True

# ---- Static files -----------------------------------------------------------------------
STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STATICFILES_DIRS = [BASE_DIR / "static"]
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {
        "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"
        if DEBUG
        else "whitenoise.storage.CompressedManifestStaticFilesStorage"
    },
}

# ---- Cache / queue ----------------------------------------------------------------------
REDIS_URL = env("REDIS_URL", "redis://localhost:6379/0")
CACHES = {"default": {"BACKEND": "django.core.cache.backends.redis.RedisCache", "LOCATION": REDIS_URL}}
if DEBUG and env("LOCAL_NO_REDIS") == "true":
    # Local tooling without Redis: in-process cache and eager tasks (workers are not running).
    CACHES = {"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"}}
    CELERY_TASK_ALWAYS_EAGER = True
CELERY_BROKER_URL = REDIS_URL
CELERY_TASK_ACKS_LATE = True
CELERY_TASK_REJECT_ON_WORKER_LOST = True
CELERY_WORKER_PREFETCH_MULTIPLIER = 1
CELERY_TASK_SERIALIZER = "json"
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TIMEZONE = TIME_ZONE
CELERY_BEAT_SCHEDULE = {
    "dispatch-scheduled-campaigns": {
        "task": "apps.campaigns.tasks.dispatch_due_campaigns",
        "schedule": 60.0,
    },
}

# ---- Email ------------------------------------------------------------------------------
EMAIL_BACKEND = env("EMAIL_BACKEND", "django.core.mail.backends.smtp.EmailBackend")
EMAIL_HOST = env("EMAIL_HOST", "")
EMAIL_PORT = int(env("EMAIL_PORT", "587"))
EMAIL_HOST_USER = env("EMAIL_HOST_USER", "")
EMAIL_HOST_PASSWORD = env("EMAIL_HOST_PASSWORD", "")
EMAIL_USE_TLS = env_bool("EMAIL_USE_TLS", True)
EMAIL_TIMEOUT = 30
# Microsoft 365 through Graph (EMAIL_BACKEND=apps.core.mail_graph.GraphEmailBackend). No mailbox password.
GRAPH_TENANT_ID = env("GRAPH_TENANT_ID", "")
GRAPH_CLIENT_ID = env("GRAPH_CLIENT_ID", "")
GRAPH_CLIENT_SECRET = env("GRAPH_CLIENT_SECRET", "")
GRAPH_SENDER = env("GRAPH_SENDER", "")
DEFAULT_FROM_EMAIL = env("DEFAULT_FROM_EMAIL", "EVE'S ARTS Academy <academy@example.com>")
SERVER_EMAIL = DEFAULT_FROM_EMAIL

EMAIL_TEST_MODE = env_bool("EMAIL_TEST_MODE", True)
# Pilot safety net for real sending: when set, real (non-test-mode) email goes ONLY to these addresses or
# @domains, and every other recipient is refused before contacting the provider. Leave empty to send normally.
EMAIL_PILOT_RECIPIENTS = [a.lower() for a in env_list("EMAIL_PILOT_RECIPIENTS", "")]
# Fail-safe: with real sending on and an empty pilot list, nobody receives email unless this is explicitly true.
# Set it only when the owner authorises sending to all employees.
EMAIL_ALLOW_ALL_RECIPIENTS = env_bool("EMAIL_ALLOW_ALL_RECIPIENTS", False)
EMAIL_TEST_BACKEND = env("EMAIL_TEST_BACKEND", "django.core.mail.backends.locmem.EmailBackend")
EMAIL_TEST_HOST = env("EMAIL_TEST_HOST", "localhost")
EMAIL_TEST_PORT = int(env("EMAIL_TEST_PORT", "1025"))
EMAIL_RATE_LIMIT = env("EMAIL_RATE_LIMIT", "5/s")
EMAIL_MAX_ATTEMPTS = int(env("EMAIL_MAX_ATTEMPTS", "5"))
# Max campaign emails sent per day (server time zone); 0 = unlimited. Extra messages wait and go out the next
# day automatically. Set a little below the provider's quota (e.g. 280 for Brevo's free 300/day).
EMAIL_DAILY_LIMIT = int(env("EMAIL_DAILY_LIMIT", "0"))

ANYMAIL = {"WEBHOOK_SECRET": env("ANYMAIL_WEBHOOK_SECRET", "")}
for key, value in os.environ.items():
    if key.startswith("ANYMAIL_") and key != "ANYMAIL_WEBHOOK_SECRET":
        setting = key[len("ANYMAIL_"):]
        try:
            ANYMAIL[setting] = json.loads(value)
        except ValueError:
            ANYMAIL[setting] = value

# ---- Logging ----------------------------------------------------------------------------
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {"plain": {"format": "%(asctime)s %(levelname)s %(name)s %(message)s"}},
    "handlers": {"console": {"class": "logging.StreamHandler", "formatter": "plain"}},
    "root": {"handlers": ["console"], "level": "INFO"},
}
