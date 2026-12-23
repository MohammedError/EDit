"""EVES ARTS Academy settings. All secrets and environment-specific values come from env vars."""

import json
import os
from datetime import timedelta
from pathlib import Path
from urllib.parse import unquote, urlparse

from django.core.exceptions import ImproperlyConfigured
from django.utils.translation import gettext_lazy as _

from celery.schedules import crontab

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
# Extra internal names (for example "django-web", the name Postal's webhooks use on the private mail network).
ALLOWED_HOSTS += env_list("DJANGO_EXTRA_ALLOWED_HOSTS", "")
CSRF_TRUSTED_ORIGINS = env_list("DJANGO_CSRF_TRUSTED_ORIGINS", "")
SITE_URL = env("SITE_URL", "http://localhost:8000").rstrip("/")
# The current address when it can change while the services run (written by deploy/academy/academy.ps1 watch), and the
# stable entry page that links meant to last go through meanwhile (apps/core/site.py). Both empty: SITE_URL is used.
SITE_URL_FILE = env("SITE_URL_FILE", "")
STABLE_ENTRY_URL = env("STABLE_ENTRY_URL", "")
COMPANY_NAME = env("COMPANY_NAME", "EVES ARTS")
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
    "apps.courses",
    "apps.outbox",  # keep last: roles are synced after the last app migrates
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
    "apps.core.middleware.ConsoleFocusMiddleware",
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
    # Employees by email on the employee page; the Administrator by username on the administrator page only.
    "apps.accounts.backends.EmployeeBackend",
    "apps.accounts.backends.AdministratorBackend",
]
PASSWORD_HASHERS = [
    "django.contrib.auth.hashers.Argon2PasswordHasher",
    "django.contrib.auth.hashers.PBKDF2PasswordHasher",
]
PASSWORD_RESET_TIMEOUT = 30 * 60  # a password reset link works for 30 minutes and once
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator", "OPTIONS": {"min_length": 12}},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]
# The earlier employee learning portal (lessons, quizzes) is retired: its pages redirect to the awareness experience.
LEGACY_EMPLOYEE_PORTAL = env_bool("LEGACY_EMPLOYEE_PORTAL", False)
# The Administrator's console shows two sections only, the authoring center and the courses. Every other management
# page stays in the code (and its data keeps working) but is not offered: opening one leads back to the console.
CONSOLE_FOCUS = env_bool("CONSOLE_FOCUS", True)
# A course can be published only when every lesson names its sources and the author has confirmed the review checks.
COURSE_REQUIRE_SOURCES = env_bool("COURSE_REQUIRE_SOURCES", True)
COURSE_REQUIRE_REVIEW = env_bool("COURSE_REQUIRE_REVIEW", True)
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
# Public, independent registration: anyone may sign up with their own address (Gmail, Outlook, ...). When false, only
# people already on the roster can sign in (the earlier company mode).
AWARENESS_OPEN_REGISTRATION = env_bool("AWARENESS_OPEN_REGISTRATION", True)
# New addresses one IP may register per day. Over the limit the API answers exactly as usual but sends nothing, so
# the limit cannot be used to find out which addresses already have an account.
AWARENESS_NEW_REGISTRATIONS_PER_IP_DAY = int(env("AWARENESS_NEW_REGISTRATIONS_PER_IP_DAY", "30"))
# Unverified sign-ups (an address typed but never confirmed) are deleted after this many days.
AWARENESS_UNVERIFIED_RETENTION_DAYS = int(env("AWARENESS_UNVERIFIED_RETENTION_DAYS", "7"))
# Certificate download links sent by email stay valid this long.
CERTIFICATE_LINK_TTL_HOURS = int(env("CERTIFICATE_LINK_TTL_HOURS", "24"))
# New certificate numbers start with this prefix (older ones keep theirs and still verify).
CERTIFICATE_ID_PREFIX = env("CERTIFICATE_ID_PREFIX", "PA").upper()[:2]

# ---- Product identity (independent platform) --------------------------------------------------------------
BRAND_NAME_AR = env("BRAND_NAME_AR", "تمهّل")
BRAND_NAME_EN = env("BRAND_NAME_EN", "Pause")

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
    # Postal posts its signed webhooks to the admin instance over the internal Docker network (pause-mail), in
    # plain HTTP. Their authenticity comes from the RSA signature, not the transport; the admin instance is never
    # reachable from the internet, and config.urls_api has no webhook routes.
    SECURE_REDIRECT_EXEMPT = [r"^webhooks/"]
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
FORMAT_MODULE_PATH = ["config.formats"]  # dates and times without commas colons or dots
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
    "course-newcomers": {"task": "apps.courses.tasks.add_newcomers", "schedule": crontab(hour=7, minute=30)},
    "offsite-backup": {"task": "apps.core.tasks.offsite_backup", "schedule": crontab(minute=20)},
    "outbox-release-stale": {"task": "apps.outbox.tasks.release_stale", "schedule": 300.0},
    "outbox-retention": {"task": "apps.outbox.tasks.apply_retention", "schedule": 6 * 3600.0},
    "outbox-relay-bounces": {"task": "apps.outbox.tasks.poll_relay_bounces", "schedule": 300.0},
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
# Personal Outlook.com mailbox through Graph with delegated OAuth (EMAIL_BACKEND=apps.core.mail_graph.GraphDelegatedBackend):
# a public client app registration (no secret), Mail.Send only, signed in once with `manage.py graph_connect`. The
# token cache is kept encrypted in the database with GRAPH_TOKEN_KEY (32 random bytes, base64url, env file only).
GRAPH_AUTHORITY = env("GRAPH_AUTHORITY", "https://login.microsoftonline.com/consumers")
GRAPH_TOKEN_KEY = env("GRAPH_TOKEN_KEY", "")
GRAPH_SENDER_NAME = env("GRAPH_SENDER_NAME", "")
# A second sending route, used only when the main one refuses (apps/core/mail_relay.py, Google Apps Script MailApp):
#   EMAIL_FALLBACK_BACKEND=apps.core.mail_relay.AppsScriptBackend
RELAY_URL = env("RELAY_URL", "")
RELAY_KEY = env("RELAY_KEY", "")  # shared with the script property RELAY_KEY; env file only
EMAIL_FALLBACK_BACKEND = env("EMAIL_FALLBACK_BACKEND", "")
DEFAULT_FROM_EMAIL = env("DEFAULT_FROM_EMAIL", "EVES ARTS Academy <academy@example.com>")
SERVER_EMAIL = DEFAULT_FROM_EMAIL

# Optional Reply-To on transactional email (empty: none; replies then go to DEFAULT_FROM_EMAIL).
EMAIL_REPLY_TO = env("EMAIL_REPLY_TO", "")
# Transactional outbox: at most this many messages per day (0 = no cap), kept this many days, retried this often.
OUTBOX_DAILY_LIMIT = int(env("OUTBOX_DAILY_LIMIT", "2000"))
# Gmail allows a personal account about 500 messages a day (support.google.com/mail/answer/22839); the Academy's live
# configuration sets the cap below that, so a fault can never get the sending account suspended.
# At most this many messages in any clock hour (0 = no limit): a steady pace the mail server never reads as a burst.
EMAIL_HOURLY_LIMIT = int(env("EMAIL_HOURLY_LIMIT", "12"))
# At most this many in a calendar day (0 = no limit), below the sending provider's free daily quota.
EMAIL_DAILY_LIMIT = int(env("EMAIL_DAILY_LIMIT", "0"))
# The From display name for every message when set (for example the name verified with the provider).
EMAIL_SENDER_NAME = env("EMAIL_SENDER_NAME", "")
OUTBOX_RETENTION_DAYS = int(env("OUTBOX_RETENTION_DAYS", "90"))
OUTBOX_MAX_ATTEMPTS = int(env("OUTBOX_MAX_ATTEMPTS", "6"))
# Postal delivery webhooks: the server's public signing key (base64 DER, from Postal), checked on every call.
POSTAL_WEBHOOK_PUBLIC_KEY = env("POSTAL_WEBHOOK_PUBLIC_KEY", "")
# True when Postal relays everything to the local test mailbox (Mailpit): "delivered" then means delivered there.
POSTAL_RELAY_IS_SANDBOX = env_bool("POSTAL_RELAY_IS_SANDBOX", False)
# Authenticated SMTP relay (for example a Gmail account with an app password, EMAIL_HOST=smtp.gmail.com): the relay
# mailbox is read over IMAP with the same account for bounces and for the delivery round-trip check
# (apps/outbox/relay.py, `manage.py verify_mail_relay`). Empty: no IMAP access.
EMAIL_RELAY_IMAP_HOST = env("EMAIL_RELAY_IMAP_HOST", "")
EMAIL_RELAY_IMAP_PORT = int(env("EMAIL_RELAY_IMAP_PORT", "993"))
# Encrypted copies of the daily backup in that mailbox (apps/core/offsite.py). 32 random bytes, base64url. Empty: off.
OFFSITE_BACKUP_KEY = env("OFFSITE_BACKUP_KEY", "")

EMAIL_TEST_MODE = env_bool("EMAIL_TEST_MODE", True)
EMAIL_TEST_BACKEND = env("EMAIL_TEST_BACKEND", "django.core.mail.backends.locmem.EmailBackend")
EMAIL_TEST_HOST = env("EMAIL_TEST_HOST", "localhost")
EMAIL_TEST_PORT = int(env("EMAIL_TEST_PORT", "1025"))

# Settings for an optional django-anymail provider backend (ANYMAIL_<SETTING> in the environment).
ANYMAIL = {}
for key, value in os.environ.items():
    if key.startswith("ANYMAIL_"):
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
