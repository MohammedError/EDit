#!/usr/bin/env python
"""Screenshots of every Pause screen and state at 1440x900, 768x1024 and 390x844, in Arabic and English, for the
visual critique passes (docs/qa/visual-critique.md). Walks the real journey against the local stack:

    .venv\\Scripts\\python scripts\\capture_screens.py --out build/critique/pass1

Needs the dev stack (web :8000, Mailpit :8025, frontend :8090). Addresses are fictitious (example.test). Writes one
PNG per screen, size and language, plus a contact sheet per screen (sheet-<screen>.png) with all six side by side.
"""

import argparse
import json
import re
import secrets
import time
import urllib.parse
import urllib.request
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parent.parent
FRONTEND = "http://localhost:8090/EDit/"
MAILPIT = "http://127.0.0.1:8025"
CONTENT = json.loads((ROOT / "content" / "awareness" / "experience.json").read_text(encoding="utf-8"))
SIZES = {"desktop": (1440, 900), "tablet": (768, 1024), "phone": (390, 844)}


def newest_code(email, seen):
    deadline = time.time() + 45
    while time.time() < deadline:
        query = urllib.parse.urlencode({"query": f'to:"{email}"', "limit": 50})
        messages = json.loads(urllib.request.urlopen(f"{MAILPIT}/api/v1/search?{query}").read())["messages"] or []
        codes = [m for m in messages if re.search(r"Confirm your email|أكّد بريدك|sign-in code|رمز الدخول", m["Subject"])]
        if len(codes) > seen:
            newest = max(codes, key=lambda m: m["Created"])
            text = json.loads(urllib.request.urlopen(f"{MAILPIT}/api/v1/message/{newest['ID']}").read())["Text"]
            return re.search(r"(?<!\d)\d{6}(?!\d)", text).group(0)
        time.sleep(0.5)
    raise RuntimeError(f"no code for {email}")


class Camera:
    def __init__(self, page, out, lang):
        self.page, self.out, self.lang, self.names = page, out, lang, []

    def __call__(self, name, *, full=True):
        self.page.wait_for_timeout(350)
        for size, (w, h) in SIZES.items():
            self.page.set_viewport_size({"width": w, "height": h})
            self.page.wait_for_timeout(120)
            self.page.screenshot(path=str(self.out / f"{name}--{self.lang}--{size}.png"), full_page=full,
                                 animations="disabled")
        self.page.set_viewport_size({"width": 1440, "height": 900})
        self.names.append(name)


def journey(browser, out, lang):
    email = f"critique-{lang}-{secrets.token_hex(3)}@example.test"
    context = browser.new_context(viewport={"width": 1440, "height": 900}, locale="ar-SA" if lang == "ar" else "en-GB",
                                  accept_downloads=False)
    page = context.new_page()
    snap = Camera(page, out, lang)
    page.goto(f"{FRONTEND}?lang={lang}")
    expect(page.locator(".landing")).to_be_visible()
    snap("01-landing")

    page.locator(".landing .actions a.btn").click()
    page.fill("#email", "not-an-email")
    page.locator("main form button[type=submit]").click()
    expect(page.locator("#email-error")).to_be_visible()
    snap("02-start-error")
    page.fill("#email", email)
    page.locator("main form button[type=submit]").click()
    expect(page).to_have_url(re.compile("#/code$"))
    code = newest_code(email, 0)
    page.fill("#code", "000000" if code != "000000" else "111111")
    expect(page.locator("#code-error")).to_be_visible()
    snap("03-code-wrong")
    page.fill("#code", code)
    expect(page).to_have_url(re.compile("#/welcome$"))
    snap("04-welcome-name")
    page.fill("#name", "ليلى المختبرة" if lang == "ar" else "Layla Tester")
    page.locator("main form button[type=submit]").click()
    expect(page).to_have_url(re.compile("#/intro$"))
    snap("05-intro")
    page.locator("main .actions a.btn").click()

    for n, scene in enumerate(CONTENT["scenes"], start=1):
        interaction = scene[lang]["interaction"]
        expect(page).to_have_url(re.compile(f"#/pause/{n}$"))
        snap(f"1{n}-pause-{n}-a-rushing")
        page.locator(".pause-btn").click()
        expect(page.locator(".task")).to_be_visible()
        page.wait_for_timeout(1400)  # the sweep finishes
        kind = interaction["type"]
        if kind == "spot":
            items = interaction["items"]
            safe = next((i for i in items if not i.get("risk")), None)
            if safe:
                page.locator(f"[data-key='{safe['key']}']").click()
            risky = [i for i in items if i.get("risk")]
            page.locator(f"[data-key='{risky[0]['key']}']").click()
            snap(f"1{n}-pause-{n}-b-looking")
            for item in risky[1:]:
                page.locator(f"[data-key='{item['key']}']").click()
        elif kind == "choose":
            wrong = next(o for o in interaction["options"] if not o.get("correct"))
            page.locator(f".task .choice[data-key='{wrong['key']}']").click()
            snap(f"1{n}-pause-{n}-b-looking")
            right = next(o for o in interaction["options"] if o.get("correct"))
            page.locator(f".task .choice[data-key='{right['key']}']").click()
        else:
            items = interaction["items"]
            page.locator(f".task .step[data-key='{items[0]['key']}']").click()
            page.locator(f".task .step[data-key='{items[-1]['key']}']").click()
            snap(f"1{n}-pause-{n}-b-looking")
            for item in items[1:]:
                page.locator(f".task .step[data-key='{item['key']}']").click()
        expect(page.locator(".keep")).to_be_visible()
        page.locator(".keep").scroll_into_view_if_needed()
        snap(f"1{n}-pause-{n}-c-keep")
        page.locator(".keep .btn").click()

    expect(page).to_have_url(re.compile("#/questions$"))
    snap("20-questions-intro")
    page.locator("main .actions a.btn").click()
    for index, question in enumerate(CONTENT["questions"]):
        expect(page).to_have_url(re.compile(f"#/question/{index + 1}$"))
        if index == 0:
            snap("21-question")
        wrong = next(k for k in question["en"]["options"] if k != question["answer"])
        page.locator(f".choices .choice[data-option='{wrong if index < 2 else question['answer']}']").click()
        expect(page.locator(".feedback")).to_be_visible()
        if index == 0:
            snap("22-question-wrong")
        if index == 2:
            snap("23-question-right")
        page.locator(".question .actions .btn").click()
    expect(page).to_have_url(re.compile("#/result$"))
    snap("24-result-fail")
    page.locator("main .actions a.btn").click()
    for index, question in enumerate(CONTENT["questions"]):
        expect(page).to_have_url(re.compile(f"#/question/{index + 1}$"))
        page.locator(f".choices .choice[data-option='{question['answer']}']").click()
        page.locator(".question .actions .btn").click()
    expect(page).to_have_url(re.compile("#/result$"))
    snap("25-result-pass")
    page.locator("main .actions a.btn").click()
    expect(page.locator(".cert-preview img")).to_be_visible(timeout=30_000)
    snap("26-certificate")
    lead = page.locator("main .lead").inner_text()
    cert_id = re.search(r"PA-[0-9A-Z]{4}-[0-9A-Z]{4}-[0-9A-Z]{4}", lead).group(0)

    page.goto(f"{FRONTEND}verify/?lang={lang}&id={cert_id}")
    expect(page.locator(".verdict.valid")).to_be_visible()
    snap("30-verify-valid")
    page.goto(f"{FRONTEND}verify/?lang={lang}&id=PA-ZZZZ-ZZZZ-ZZZ1")
    expect(page.locator(".verdict.invalid")).to_be_visible()
    snap("31-verify-not-found")

    page.goto(f"{FRONTEND}#/retrieve")
    page.fill("#retrieve-email", email)
    page.locator("main form button[type=submit]").click()
    expect(page.locator(".notice--good")).to_be_visible()
    snap("32-retrieve-sent")
    page.goto(f"{FRONTEND}#/download/not-a-real-token")
    expect(page.locator(".state-screen")).to_be_visible()
    snap("33-link-invalid")
    page.evaluate("sessionStorage.setItem('pause.session', 'expired'); history.replaceState(null, '', '#/intro')")
    page.reload()
    expect(page.locator(".state-screen")).to_be_visible()
    snap("34-session-expired")
    page.route(re.compile(r".*/api/v1/.*"), lambda route: route.abort())
    page.goto(f"{FRONTEND}#/start")
    page.fill("#email", email)
    page.locator("main form button[type=submit]").click()
    expect(page.locator(".state-screen.warn")).to_be_visible()
    snap("35-unavailable")
    page.unroute(re.compile(r".*/api/v1/.*"))
    page.goto(f"{FRONTEND}#/nowhere")
    expect(page.locator(".state-screen")).to_be_visible()
    snap("36-not-found")
    context.close()
    return snap.names


def contact_sheets(out, names):
    from PIL import Image

    for name in names:
        tiles = []
        for lang in ("ar", "en"):
            for size in SIZES:
                image = Image.open(out / f"{name}--{lang}--{size}.png").convert("RGB")
                scale = 520 / image.height if image.height > 520 * 3 else 0.36
                tiles.append(image.resize((max(1, int(image.width * scale)), max(1, int(image.height * scale)))))
        width = sum(t.width for t in tiles) + 20 * (len(tiles) + 1)
        height = max(t.height for t in tiles) + 40
        sheet = Image.new("RGB", (width, height), "#9AA5A2")
        x = 20
        for tile in tiles:
            sheet.paste(tile, (x, 20))
            x += tile.width + 20
        sheet.save(out / f"sheet-{name}.png")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", default="build/critique/pass1")
    parser.add_argument("--channel", default="msedge")
    args = parser.parse_args()
    out = ROOT / args.out
    out.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel=args.channel)
        names = journey(browser, out, "ar")
        journey(browser, out, "en")
        browser.close()
    contact_sheets(out, names)
    print(f"{len(names)} screens x 3 sizes x 2 languages -> {out}")


if __name__ == "__main__":
    main()
