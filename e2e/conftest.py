"""Browser end-to-end tests.

The academy suites (test_studio, test_learner, test_refinement, test_compatibility) start their own server on a
throwaway SQLite database and never touch the live stack:

    .venv\\Scripts\\python -m pytest -c e2e/pytest.ini e2e/test_studio.py e2e/test_learner.py e2e/test_refinement.py e2e/test_compatibility.py

They run in an installed browser, named by E2E_CHANNEL: `msedge` (Microsoft Edge, the default) or `chrome` (Google
Chrome). An empty E2E_CHANNEL means Playwright's own bundled Chromium, which is not installed on the owner's PC. The
run ends with a line naming the browser and its exact version, so a report never confuses Google Chrome with
Playwright Chromium.

The two older suites (test_accessibility, test_acceptance_flow) cover the retired public Pause journey. Its public API
is closed on the academy (deploy/academy/Caddyfile) and its stack no longer exists, so they are skipped unless
E2E_PAUSE=1 is set, against that stack. What follows describes them.

Run against the local Docker stack (web on :8000, Mailpit on :8025, the dev frontend on :8090):

    .venv\\Scripts\\python -m pip install -r requirements-e2e.txt
    .venv\\Scripts\\python scripts\\build_web.py --env dev
    .venv\\Scripts\\python -m pytest -c e2e/pytest.ini e2e

Everything here is fictitious: addresses are on the reserved example.test domain, emails go to Mailpit (a sandbox),
and the admin account is created for the run with a random password that is never printed or stored.
Set E2E_SCREENSHOTS=<directory> to save screenshots of the key screens, E2E_HEADED=1 to watch.

Against the production rehearsal (docs/deployment.md, "Rehearsal") set E2E_FRONTEND, E2E_SERVER,
E2E_MAILPIT, E2E_COMPOSE (the compose command for that stack) and E2E_INSECURE_TLS=1 (Caddy's local CA).
"""

import json
import os
import re
import secrets
import shlex
import ssl
import subprocess
import time
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path

import pytest
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
FRONTEND = os.environ.get("E2E_FRONTEND", "http://localhost:8090/EDit/")
SERVER = os.environ.get("E2E_SERVER", "http://127.0.0.1:8000")
MAILPIT = os.environ.get("E2E_MAILPIT", "http://127.0.0.1:8025")
SHOTS = os.environ.get("E2E_SCREENSHOTS")
COMPOSE = shlex.split(os.environ.get("E2E_COMPOSE", "docker compose"))
INSECURE_TLS = os.environ.get("E2E_INSECURE_TLS") == "1"  # only for a local CA (the rehearsal), never a real host
CONTENT = json.loads((ROOT / "content" / "awareness" / "experience.json").read_text(encoding="utf-8"))

_TLS = {"ignore_https_errors": True} if INSECURE_TLS else {}
MOBILE = {"viewport": {"width": 390, "height": 844}, "device_scale_factor": 2, "is_mobile": True, "has_touch": True,
          **_TLS}
DESKTOP = {"viewport": {"width": 1366, "height": 900}, **_TLS}


# ---- Stack helpers ----------------------------------------------------------------------------------------------

def django_shell(code):
    """Run Python in the web container's Django shell (stdin, so nothing sensitive shows in a process list)."""
    done = subprocess.run([*COMPOSE, "exec", "-T", "web", "python", "manage.py", "shell"],
                          input=code, text=True, encoding="utf-8", capture_output=True, cwd=ROOT, timeout=120)
    if done.returncode:
        raise RuntimeError(f"Django shell failed:\n{done.stderr[-2000:]}")
    marker = [line for line in done.stdout.splitlines() if line.startswith("E2E:")]
    return json.loads(marker[-1][4:]) if marker else None


def end_resend_cooldown(email):
    """Simulate the 60-second wait between code requests (the server enforces it per address)."""
    django_shell(f"""
from django.core.cache import cache
from apps.core import ratelimit
cache.delete("awareness:cooldown:" + ratelimit.digest({email.lower()!r}, "awareness-email"))
""")


def _get(url):
    context = ssl._create_unverified_context() if INSECURE_TLS else None
    with urllib.request.urlopen(url, timeout=15, context=context) as response:
        return response.read()


class Mailpit:
    """Reads the test-mode inbox. Searches are always scoped to this run's unique addresses."""

    def search(self, query):
        data = json.loads(_get(f"{MAILPIT}/api/v1/search?{urllib.parse.urlencode({'query': query, 'limit': 200})}"))
        return data.get("messages") or []

    def message(self, message_id):
        return json.loads(_get(f"{MAILPIT}/api/v1/message/{message_id}"))

    def part(self, message_id, part_id):
        return _get(f"{MAILPIT}/api/v1/message/{message_id}/part/{part_id}")

    def of_kind(self, to, kind):
        return sorted((m for m in self.search(f'to:"{to}"') if kind_of(m["Subject"]) == kind),
                      key=lambda m: m["Created"])

    def wait_kind(self, to, kind, *, count=1, timeout=45):
        deadline = time.time() + timeout
        while True:
            found = self.of_kind(to, kind)
            if len(found) >= count:
                return found
            if time.time() > deadline:
                raise AssertionError(f"Expected {count} {kind} email(s) to {to}, found {len(found)}")
            time.sleep(0.5)

    def new_code(self, to, *, seen):
        """The 6-digit code from the newest sign-in email, once there are more than `seen` of them."""
        newest = self.wait_kind(to, "code", count=seen + 1)[-1]
        match = re.search(r"(?<!\d)(\d{6})(?!\d)", self.message(newest["ID"])["Text"])
        assert match, "no 6-digit code in the sign-in email"
        return match.group(1)


KINDS = {  # subject fragments (apps/outbox/copy.py and the campaign templates), checked in this order
    "code": ("Confirm your email to begin", "أكّد بريدك لتبدأ", "Your sign-in code for", "رمز الدخول إلى"),
    "welcome": ("Your email is confirmed", "تم تأكيد بريدك"),
    "reissued": ("Your corrected certificate", "شهادتك المصحّحة"),
    "link": ("download link inside", "رابط التنزيل"),
    "certificate": ("you completed Five Pauses", "أتممت «خمس وقفات»"),
    "invitation": ("Invitation:", "دعوة:"),
    "reminder": ("Reminder:", "تذكير:"),
}


def kind_of(subject):
    for kind, prefixes in KINDS.items():
        if any(prefix in subject for prefix in prefixes):
            return kind
    return "other"


# ---- Fixtures ---------------------------------------------------------------------------------------------------

@pytest.fixture(scope="session")
def run_id():
    return datetime.now().strftime("%m%d%H%M") + secrets.token_hex(2)


@pytest.fixture(scope="session")
def mailpit():
    try:
        _get(f"{MAILPIT}/api/v1/info")
        _get(f"{SERVER}/healthz")
        _get(FRONTEND)
    except OSError as exc:
        pytest.exit(f"The stack is not running ({exc}). Start it with: docker compose up -d", returncode=2)
    return Mailpit()


@pytest.fixture(scope="session")
def admin(run_id):
    email = f"e2e-admin-{run_id}@example.test"
    password = secrets.token_urlsafe(24)
    django_shell(f"""
from django.contrib.auth.models import Group
from apps.accounts.models import User
user = User.objects.create_user(email={email!r}, password={password!r}, full_name="E2E Admin")
user.groups.add(Group.objects.get(name="system_admin"))
print("E2E:" + "{{}}")
""")
    return {"email": email, "password": password}


BROWSERS = {"msedge": "Microsoft Edge (installed)", "chrome": "Google Chrome (installed)", "": "Playwright Chromium (bundled)"}
_RAN = {}


@pytest.fixture(scope="session")
def browser():
    channel = os.environ.get("E2E_CHANNEL", "msedge")
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel=channel or None, headless=not os.environ.get("E2E_HEADED"))
        _RAN["browser"] = f"{BROWSERS.get(channel, channel)} {browser.version}"
        yield browser
        browser.close()


def pytest_terminal_summary(terminalreporter):
    """Name the browser that actually ran, with its version, at the end of every run."""
    if "browser" in _RAN:
        terminalreporter.write_line(f"browser: {_RAN['browser']}")


@pytest.fixture(scope="session")
def shared():
    """State handed from one step of the acceptance flow to the next (the tests run in file order)."""
    return {}


def shot(page, name):
    if SHOTS:
        Path(SHOTS).mkdir(parents=True, exist_ok=True)
        page.wait_for_timeout(400)  # let entrance transitions settle
        page.screenshot(path=str(Path(SHOTS) / f"{name}.png"), full_page=True, animations="disabled")
