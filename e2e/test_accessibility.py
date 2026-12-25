"""Automated accessibility scan (axe-core, WCAG 2.2 A/AA rules) of every journey screen, its error states, the
verification page and the main admin pages, in Arabic and English. Fails on serious or critical violations and
prints the moderate/minor ones. Automated checks find only part of the problems: keyboard and screen-reader
passes are still done by hand (docs/qa/acceptance-criteria.md).
"""

import os
import re

import pytest
from axe_playwright_python.sync_playwright import Axe
from conftest import CONTENT, DESKTOP, FRONTEND, MOBILE, SERVER, end_resend_cooldown
from playwright.sync_api import expect


pytestmark = pytest.mark.skipif(os.environ.get("E2E_PAUSE") != "1", reason="the retired Pause journey: its public API is "
                                "closed on the academy (deploy/academy/Caddyfile) and its stack no longer exists; E2E_PAUSE=1 runs it there")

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


# Entrance animations fade blocks in; contrast must be measured on the final colours, so wait until every finite,
# short animation has finished (the 28 s fuse and the blinking dot keep running and are ignored).
SETTLED = """() => document.getAnimations().every((a) => {
  const timing = a.effect ? a.effect.getComputedTiming() : null;
  return a.playState !== "running" || !timing || timing.iterations === Infinity || timing.duration > 2000;
})"""


def scan(page, label, findings):
    page.wait_for_function(SETTLED, timeout=5000)
    page.wait_for_timeout(100)
    result = AXE.run(page, options=OPTIONS)
    findings.extend((label, v) for v in result.response["violations"])
    blocking = [v for v in result.response["violations"] if v["impact"] in BLOCKING]
    assert not blocking, f"{label}: " + "; ".join(
        f"{v['id']} ({v['impact']}): {v['help']} at {[n['target'] for n in v['nodes']][:3]}" for v in blocking)


@pytest.fixture(scope="module")
def person(run_id):
    return {"name": "Axe Test", "email": f"e2e-{run_id}-axe@example.test"}


def at(page, route):
    expect(page).to_have_url(re.compile(rf"#/{route}$"))


def submit(page):
    page.locator("main form button[type=submit]").first.click()


def finish_interaction(page, interaction):
    kind = interaction["type"]
    if kind == "spot":
        for item in interaction["items"]:
            if item.get("risk"):
                page.locator(f"[data-key='{item['key']}']").click()
    elif kind == "choose":
        wrong = next(o for o in interaction["options"] if not o.get("correct"))
        page.locator(f".task .choice[data-key='{wrong['key']}']").click()
        right = next(o for o in interaction["options"] if o.get("correct"))
        page.locator(f".task .choice[data-key='{right['key']}']").click()
    else:
        for item in interaction["items"]:
            page.locator(f".task .step[data-key='{item['key']}']").click()


@pytest.mark.parametrize("locale,size", [("en-GB", DESKTOP), ("ar-SA", MOBILE)], ids=["en-desktop", "ar-mobile"])
def test_journey_screens(browser, mailpit, person, findings, shared, locale, size):
    lang = locale[:2]
    page = browser.new_context(**size, locale=locale).new_page()
    page.goto(f"{FRONTEND}?lang={lang}")
    expect(page.locator(".landing")).to_be_visible()
    scan(page, f"{lang} landing", findings)

    page.locator(".landing .actions a.btn").click()
    at(page, "start")
    page.fill("#email", "not-an-email")
    submit(page)
    expect(page.locator("#email-error")).to_be_visible()
    scan(page, f"{lang} start (error)", findings)
    seen = len(mailpit.of_kind(person["email"], "code"))
    if seen:  # the second language run asks again within the resend minute
        end_resend_cooldown(person["email"])
    page.fill("#email", person["email"])
    submit(page)

    at(page, "code")
    code = mailpit.new_code(person["email"], seen=seen)
    page.fill("#code", "000000" if code != "000000" else "111111")
    expect(page.locator("#code-error")).to_be_visible()
    scan(page, f"{lang} code (error)", findings)
    page.fill("#code", code)
    at(page, "welcome")

    if lang == "en":
        submit(page)
        expect(page.locator("#name-error")).to_be_visible()
        scan(page, f"{lang} name (error)", findings)
        page.fill("#name", person["name"])
        submit(page)
        at(page, "intro")
        scan(page, f"{lang} intro", findings)
        page.locator("main .actions a.btn").click()
        for n, scene in enumerate(CONTENT["scenes"], start=1):
            at(page, f"pause/{n}")
            scan(page, f"{lang} pause {n} (rushing)", findings)
            page.locator(".pause-btn").click()
            expect(page.locator(".task")).to_be_visible()
            finish_interaction(page, scene["en"]["interaction"])
            expect(page.locator(".keep")).to_be_visible()
            scan(page, f"{lang} pause {n} (done)", findings)
            page.locator(".keep .btn").click()
        at(page, "questions")
        scan(page, f"{lang} questions intro", findings)
        page.locator("main .actions a.btn").click()
        for index, question in enumerate(CONTENT["questions"]):
            at(page, f"question/{index + 1}")
            if index == 0:
                scan(page, f"{lang} question", findings)
            wrong = next(k for k in question["en"]["options"] if k != question["answer"])
            key = wrong if index < 2 else question["answer"]
            page.locator(f".choices .choice[data-option='{key}']").click()
            expect(page.locator(".feedback")).to_be_visible()
            if index < 2:
                scan(page, f"{lang} question {index + 1} (feedback)", findings)
            page.locator(".question .actions .btn").click()
        at(page, "result")
        scan(page, f"{lang} result (retry)", findings)
        page.locator("main .actions a.btn").click()
        for index, question in enumerate(CONTENT["questions"]):
            at(page, f"question/{index + 1}")
            page.locator(f".choices .choice[data-option='{question['answer']}']").click()
            page.locator(".question .actions .btn").click()
        at(page, "result")
        scan(page, f"{lang} result (passed)", findings)
        page.locator("main .actions a.btn").click()
    else:
        scan(page, f"{lang} welcome back", findings)
        page.locator("main .actions a.btn").click()
    at(page, "certificate")
    expect(page.locator(".cert-preview img")).to_be_visible(timeout=30_000)
    scan(page, f"{lang} certificate", findings)
    cert_pattern = re.compile(r"PA-[0-9A-Z]{4}-[0-9A-Z]{4}-[0-9A-Z]{4}")
    expect(page.locator("main .lead")).to_contain_text(cert_pattern)
    shared["axe_cert"] = cert_pattern.search(page.locator("main .lead").inner_text()).group(0)

    page.goto(f"{FRONTEND}#/retrieve")
    page.fill("#retrieve-email", person["email"])
    submit(page)
    expect(page.locator(".notice--good")).to_be_visible()
    scan(page, f"{lang} retrieve (sent)", findings)
    page.goto(f"{FRONTEND}#/download/not-a-token")
    expect(page.locator(".state-screen")).to_be_visible()
    scan(page, f"{lang} download (invalid link)", findings)
    page.goto(f"{FRONTEND}#/no-such-page")
    expect(page.locator(".state-screen")).to_be_visible()
    scan(page, f"{lang} not found", findings)
    # A stored token the server no longer accepts; replaceState changes the address without routing first.
    page.evaluate("sessionStorage.setItem('pause.session', 'expired'); history.replaceState(null, '', '#/intro')")
    page.reload()
    expect(page.locator(".state-screen")).to_be_visible()
    scan(page, f"{lang} session expired", findings)


@pytest.mark.parametrize("locale", ["en-GB", "ar-SA"])
def test_verification_page(browser, findings, shared, locale):
    lang = locale[:2]
    page = browser.new_context(**DESKTOP, locale=locale).new_page()
    page.goto(f"{FRONTEND}verify/?lang={lang}")
    scan(page, f"{lang} verify (empty)", findings)
    page.locator("main form button[type=submit]").click()
    expect(page.locator("#certificate-id-error")).to_be_visible()
    scan(page, f"{lang} verify (error)", findings)
    page.goto(f"{FRONTEND}verify/?lang={lang}&id={shared['axe_cert']}")
    expect(page.locator(".verdict.valid")).to_be_visible()
    scan(page, f"{lang} verify (valid)", findings)
    page.goto(f"{FRONTEND}verify/?lang={lang}&id=PA-ZZZZ-ZZZZ-ZZZ1")
    expect(page.locator(".verdict.invalid")).to_be_visible()
    scan(page, f"{lang} verify (not found)", findings)


ADMIN_PAGES = [
    ("dashboard", "/manage/"),
    ("employees", "/manage/employees/"),
    ("new employee", "/manage/employees/new/"),
    ("import", "/manage/employees/import/"),
    ("organisation", "/manage/employees/organisation/"),
    ("results", "/manage/awareness/"),
    ("certificates", "/manage/awareness/certificates/"),
    ("email provider", "/manage/email-provider/"),
    ("email log", "/manage/email-log/"),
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
