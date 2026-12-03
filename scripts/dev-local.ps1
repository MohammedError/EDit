# Run the app locally WITHOUT Docker (SQLite, no Redis, emails in memory). For quick UI work only.
# Usage: powershell -ExecutionPolicy Bypass -File scripts/dev-local.ps1
$ErrorActionPreference = "Stop"
Set-Location (Split-Path $PSScriptRoot -Parent)
$env:DJANGO_DEBUG = "true"
$env:DJANGO_SECRET_KEY = "dev-local-only"
$env:DATABASE_URL = "sqlite:///local.sqlite3"
$env:LOCAL_NO_REDIS = "true"
$env:EMAIL_TEST_MODE = "true"
$env:EMAIL_TEST_BACKEND = "django.core.mail.backends.console.EmailBackend"
$gettext = Join-Path $env:LOCALAPPDATA "Programs\gettext\bin"
if (Test-Path $gettext) { $env:Path = "$gettext;$env:Path"; & .\.venv\Scripts\python.exe manage.py compilemessages --ignore=.venv -v 0 }
& .\.venv\Scripts\python.exe manage.py migrate --noinput -v 0
& .\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
