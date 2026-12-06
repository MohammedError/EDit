"""Automated accessibility scan (axe-core, WCAG 2.2 A/AA rules) of every journey screen, its error states, the
verification page and the main admin pages, in Arabic and English. Fails on serious or critical violations and
prints the moderate/minor ones. Automated checks find only part of the problems: keyboard and screen-reader
passes are still done by hand (docs/qa/acceptance-criteria.md).
"""

import re

import pytest
from axe_playwright_python.sync_playwright import Axe
from conftest import CONTENT, DESKTOP, FRONTEND, MOBILE, SERVER, django_shell, end_resend_cooldown
from playwright.sync_api import expect

AXE = Axe()
OPTIONS = {"runOnly": {"type": "tag", "values": ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa", "best-practice"]}}
BLOCKING = {"serious", "critical"}


@pytest.fixture(scope="module")
def findings():
    found = []
    yield found
    for label, violation in found:
        print(f"[{violation['impact']}] {label}: {violation['id']} - {violation['help']} "
              f"({len(violation['nodes'])} element(s): {violation['nodes'][0]['target']})")


def scan(page, label, findings):
    page.wait_for_timeout(300)  # let entrance transitions settle (contrast is measured on the final colours)
    result = AXE.run(page, options=OPTIONS)
    findings.extend((label, v) for v in result.response["violations"])
    blocking = [v for v in result.response["violations"] if v["impact"] in BLOCKING]
    assert not blocking, f"{label}: " + "; ".join(
        f"{v['id']} ({v['impact']}): {v['help']} at {[n['target'] for n in v['nodes']][:3]}" for v in blocking)


@pytest.fixture(scope="module")
def employee(run_id):
    email = f"e2e-{run_id}-axe@example.test"
    django_shell(f"""
from apps.people.models import Employee
Employee.objects.create(full_name="Axe Test", email={email!r}, preferred_language="en")
""")
    return {"name": "Axe Test", "email": email}


def at(page, route):
    expect(page).to_have_url(re.compile(rf"#/{route}$"))


@pytest.mark.parametrize("locale,size", [("en-GB", DESKTOP), ("ar-SA", MOBILE)], ids=["en-desktop", "ar-mobile"])
def test_journey_screens(browser, mailpit, employee, findings, shared, locale, size):
    lang = locale[:2]
    page = browser.new_context(**size, locale=locale).new_page()
    page.goto(f"{FRONTEND}?lang={lang}")
    scan(page, f"{lang} welcome", findings)

    page.locator(".welcome .actions button").click()
    at(page, "name")
    page.locator("main form button[type=submit]").click()
    expect(page.locator(".field__error")).to_be_visible()
    scan(page, f"{lang} name (error)", findings)
    page.fill("#name", employee["name"])
    page.locator("main form button[type=submit]").click()

    at(page, "email")
    page.fill("#email", "not-an-email")
    page.locator("main form button[type=submit]").click()
    expect(page.locator(".field__error")).to_be_visible()
    scan(page, f"{lang} email (error)", findings)
    seen = len(mailpit.of_kind(employee["email"], "code"))
    if seen:  # the second language run asks again within the resend minute
        end_resend_cooldown(employee["email"])
    page.fill("#email", employee["email"])
    page.locator("main form button[type=submit]").click()

    at(page, "code")
    code = mailpit.new_code(employee["email"], seen=seen)
    page.fill("#code", "000000" if code != "000000" else "111111")
    page.locator("main form button[type=submit]").click()
    expect(page.locator(".field__error")).to_be_visible()
    scan(page, f"{lang} code (error)", findings)
    page.fill("#code", code)
    page.locator("main form button[type=submit]").click()

    if lang == "en":
        for n in range(1, len(CONTENT["scenes"]) + 1):
            at(page, f"scene/{n}")
            scan(page, f"{lang} scene {n}", findings)
            page.locator(".scene__close .actions button").click()
        for index, question in enumerate(CONTENT["questions"]):
            at(page, f"question/{index + 1}")
            form = page.locator("form.question")
            if index == 0:
                form.locator("button[type=submit]").click()
                scan(page, f"{lang} question (no choice)", findings)
            wrong = next(k for k in question["en"]["options"] if k != question["answer"])
            key = wrong if index < 2 else question["answer"]
            form.locator("label.choice", has=page.locator(f"input[value='{key}']")).click()
            form.locator("button[type=submit]").click()
            expect(form.locator(".feedback")).to_be_visible()
            if index < 2:
                scan(page, f"{lang} question {index + 1} (feedback)", findings)
            form.locator(".actions button[type=button]").click()
        at(page, "result")
        scan(page, f"{lang} result (retry)", findings)
        page.locator("main .actions button").click()
        for index, question in enumerate(CONTENT["questions"]):
            at(page, f"question/{index + 1}")
            form = page.locator("form.question")
            form.locator("label.choice", has=page.locator(f"input[value='{question['answer']}']")).click()
            form.locator("button[type=submit]").click()
            form.locator(".actions button[type=button]").click()
    at(page, "done")
    expect(page.locator(".certificate__frame img")).to_be_visible(timeout=30_000)
    scan(page, f"{lang} certificate", findings)
    shared["axe_cert"] = page.locator(".certificate .meta bdi.mono").inner_text().strip()


@pytest.mark.parametrize("locale", ["en-GB", "ar-SA"])
def test_verification_page(browser, findings, shared, locale):
    lang = locale[:2]
    page = browser.new_context(**DESKTOP, locale=locale).new_page()
    page.goto(f"{FRONTEND}verify/?lang={lang}")
    scan(page, f"{lang} verify (empty)", findings)
    page.locator("main form button[type=submit]").click()
    expect(page.locator(".field__error")).to_be_visible()
    scan(page, f"{lang} verify (error)", findings)
    page.goto(f"{FRONTEND}verify/?lang={lang}&id={shared['axe_cert']}")
    expect(page.locator(".verdict--valid")).to_be_visible()
    scan(page, f"{lang} verify (valid)", findings)
    page.goto(f"{FRONTEND}verify/?lang={lang}&id=EA-ZZZZ-ZZZZ-ZZZ1")
    expect(page.locator(".verdict--missing")).to_be_visible()
    scan(page, f"{lang} verify (not found)", findings)


ADMIN_PAGES = [
    ("dashboard", "/manage/"),
    ("employees", "/manage/employees/"),
    ("new employee", "/manage/employees/new/"),
    ("import", "/manage/employees/import/"),
    ("organisation", "/manage/employees/organisation/"),
    ("campaigns", "/manage/campaigns/"),
    ("new invitation", "/manage/campaigns/new/?kind=invitation"),
    ("results", "/manage/awareness/"),
    ("certificates", "/manage/awareness/certificates/"),
    ("email provider", "/manage/email-provider/"),
    ("audit log", "/manage/audit/"),
]


def test_admin_pages(browser, admin, findings):
    page = browser.new_context(**DESKTOP).new_page()
    page.goto(f"{SERVER}/accounts/login/")
    scan(page, "admin sign-in", findings)
    page.fill("#id_username", admin["email"])
    page.fill("#id_password", admin["password"])
    page.locator("form:has(#id_password) button[type=submit]").click()
    expect(page).to_have_url(re.compile(r"/manage/$"))
    for label, path in ADMIN_PAGES:
        page.goto(f"{SERVER}{path}")
        scan(page, f"admin {label}", findings)
    page.goto(f"{SERVER}/manage/awareness/")
    participant = page.locator("a[href*='/participants/']").first
    if participant.count():
        participant.click()
        scan(page, "admin participant", findings)
