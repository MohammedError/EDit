"""Real screenshots of the Academy for before and after comparisons (docs/academy/screens/<set>/).

Usage: python scripts/capture_academy.py <set> [base_url]
Signs in on the local development server with the local test accounts whose passwords are read from files given by
the environment (CAPTURE_EMPLOYEE_EMAIL, CAPTURE_EMPLOYEE_PASSWORD_FILE, CAPTURE_ADMIN_USERNAME,
CAPTURE_ADMIN_PASSWORD_FILE). Nothing is captured from real accounts. Public pages only when no account is given.
"""

import json
import os
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

SET = sys.argv[1] if len(sys.argv) > 1 else "before"
BASE = (sys.argv[2] if len(sys.argv) > 2 else "http://localhost:8000").rstrip("/")
OUT = Path(__file__).resolve().parent.parent / "docs" / "academy" / "screens" / SET
OUT.mkdir(parents=True, exist_ok=True)
IDS = json.loads(os.environ.get("CAPTURE_IDS", "{}"))
SIZES = {"phone": (390, 844), "desktop": (1440, 900)}

PUBLIC = [("signin", "/accounts/login/"), ("signup", "/sign-up/"), ("password", "/password/"),
          ("admin-signin", "/administrator/sign-in/"), ("not-found", "/no-such-page/")]
EMPLOYEE = [("home", "/learn/"), ("account", "/account/")]
if IDS.get("course"):
    EMPLOYEE += [("course", f"/learn/{IDS['course']}/"), ("lesson", f"/learn/{IDS['course']}/{IDS['lesson']}/")]
ADMIN = [("create", "/studio/"), ("courses", "/studio/courses/")]
if IDS.get("course"):
    ADMIN += [("editor-content", f"/studio/courses/{IDS['course']}/#content"), ("editor-share", f"/studio/courses/{IDS['course']}/#share")]


def shoot(page, name, path, lang, size):
    page.goto(BASE + path, wait_until="networkidle")
    page.wait_for_timeout(700)
    file = OUT / f"{name}-{lang}-{size}.png"
    page.screenshot(path=str(file), full_page=True)
    return file.name


def context(browser, lang, size):
    width, height = SIZES[size]
    ctx = browser.new_context(viewport={"width": width, "height": height}, device_scale_factor=1,
                              is_mobile=size == "phone", locale="ar-SA" if lang == "ar" else "en-GB")
    ctx.add_cookies([{"name": "academy_language", "value": lang, "url": BASE}])
    return ctx


def sign_in(page, path, fields):
    page.goto(BASE + path, wait_until="networkidle")
    for selector, value in fields:
        page.fill(selector, value)
    page.locator("form button[type=submit], form .button").first.click()
    page.wait_for_load_state("networkidle")


def main():
    done = []
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge")
        for lang in ("ar", "en"):
            for size in SIZES:
                ctx = context(browser, lang, size)
                page = ctx.new_page()
                for name, path in PUBLIC:
                    done.append(shoot(page, name, path, lang, size))
                ctx.close()
                email, pw_file = os.environ.get("CAPTURE_EMPLOYEE_EMAIL"), os.environ.get("CAPTURE_EMPLOYEE_PASSWORD_FILE")
                if email and pw_file:
                    ctx = context(browser, lang, size)
                    page = ctx.new_page()
                    sign_in(page, "/accounts/login/", [("input[name=username]", email), ("input[name=password]", Path(pw_file).read_text().strip())])
                    for name, path in EMPLOYEE:
                        done.append(shoot(page, name, path, lang, size))
                    ctx.close()
                user, pw_file = os.environ.get("CAPTURE_ADMIN_USERNAME"), os.environ.get("CAPTURE_ADMIN_PASSWORD_FILE")
                if user and pw_file:
                    ctx = context(browser, lang, size)
                    page = ctx.new_page()
                    sign_in(page, "/administrator/sign-in/", [("input[name=username]", user), ("input[name=password]", Path(pw_file).read_text().strip())])
                    for name, path in ADMIN:
                        done.append(shoot(page, name, path, lang, size))
                    ctx.close()
        browser.close()
    print(len(done), "screenshots in", OUT)


if __name__ == "__main__":
    main()
