#!/usr/bin/env python
"""End-to-end check of the DEPLOYED Pause site: the public URL on GitHub Pages, the API through the tunnel, and the
emails as they really arrive.

    .venv\\Scripts\\python scripts\\public_check.py --mailbox imap      # real email: reads the relay mailbox over IMAP
    .venv\\Scripts\\python scripts\\public_check.py --mailbox mailpit   # sandbox: reads the local Mailpit

Steps, each recorded in build/public-check/<run>/report.json (with the PDFs and screenshots):
  1. register with an email address and the code emailed to it (wrong code first)
  2. the five pauses, the questions failed once (server-side score 3/5) and passed (5/5)
  3. the certificate: both PDFs downloaded; the QR code in each is decoded and must open public verification,
     which must say "valid" in a fresh browser with no session
  4. the certificate email: arrives with the PDF attached, whose QR code decodes to the same address
  5. sign-in on a second device with a new emailed code: the same certificate, no name asked again
  6. retrieval by emailed link on a third device, and a PDF downloaded from it
  7. verification of an unknown number says "not found"

In IMAP mode the address is a plus-address of the relay account (name+pause-<random>@domain), so every run is a new
registration that still lands in a mailbox this script can read. Credentials come from the env file (git-ignored)
and are never printed.
"""

import argparse
import email
import imaplib
import json
import re
import secrets
import sys
import time
import urllib.parse
import urllib.request
from email import policy
from datetime import timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parent.parent
CONTENT = json.loads((ROOT / "content" / "awareness" / "experience.json").read_text(encoding="utf-8"))
CERT_ID = re.compile(r"PA-[0-9A-Z]{4}-[0-9A-Z]{4}-[0-9A-Z]{4}")
CODE = re.compile(r"(?<!\d)\d{6}(?!\d)")
SUBJECTS = {
    "code": r"Confirm your email|sign-in code|أكّد بريدك|رمز الدخول",
    "certificate": r"Certificate PA-|الشهادة PA-",
    "link": r"download link inside|رابط التنزيل",
}


def mask(address):
    local, _, domain = address.partition("@")
    return f"{local[:2]}***@{domain[:2]}***"


def read_env(path):
    values = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        match = re.match(r"^\s*([A-Za-z_][A-Za-z0-9_]*)=(.*)$", line)
        if match:
            value = match.group(2).strip()
            if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
                value = value[1:-1]
            values[match.group(1)] = value
    return values


# ---- Mailboxes ----------------------------------------------------------------------------------------------------

class Received:
    def __init__(self, raw, where):
        self.msg = email.message_from_bytes(raw, policy=policy.default)
        self.where = where
        body = self.msg.get_body(preferencelist=("plain",))
        self.text = body.get_content() if body is not None else ""
        html = self.msg.get_body(preferencelist=("html",))
        self.html = html.get_content() if html is not None else ""
        self.subject = str(self.msg["Subject"] or "")
        self.attachments = [(part.get_filename(), part.get_content_type(), part.get_payload(decode=True))
                            for part in self.msg.iter_attachments()]
        try:
            sent = parsedate_to_datetime(str(self.msg["Date"]))
            # "-0000" (RFC 5322: UTC, origin zone unknown) parses as a naive datetime: it is still UTC.
            self.date = (sent if sent.tzinfo else sent.replace(tzinfo=timezone.utc)).timestamp()
        except (TypeError, ValueError):
            self.date = 0.0


class Mailpit:
    """The local sandbox. Nothing found here has left this computer."""

    real = False

    def __init__(self, base):
        self.base = base.rstrip("/")

    def wait(self, to, kind, after, timeout=90):
        deadline = time.time() + timeout
        while time.time() < deadline:
            query = urllib.parse.urlencode({"query": f'to:"{to}"', "limit": 50})
            found = json.loads(urllib.request.urlopen(f"{self.base}/api/v1/search?{query}").read())["messages"] or []
            for item in sorted(found, key=lambda m: m["Created"], reverse=True):
                if re.search(SUBJECTS[kind], item["Subject"]):
                    raw = urllib.request.urlopen(f"{self.base}/api/v1/message/{item['ID']}/raw").read()
                    message = Received(raw, "mailpit (local sandbox)")
                    if message.date >= after - 5:
                        return message
            time.sleep(1)
        raise AssertionError(f"no {kind} email for {mask(to)} within {timeout}s")


class Imap:
    """A real mailbox, read over IMAP: what is found here was delivered by the internet's mail system."""

    real = True

    def __init__(self, host, port, user, password):
        self.host, self.port, self.user, self.password = host, int(port), user, password

    def _folders(self, imap):
        typ, rows = imap.list()
        named = {}
        for row in rows or []:
            line = row.decode("utf-8", "replace")
            match = re.match(r'^\((?P<flags>[^)]*)\)\s+"[^"]*"\s+(?P<name>.+)$', line)
            if match:
                for flag in ("\\All", "\\Junk"):
                    if flag.lower() in match.group("flags").lower():
                        named[flag] = match.group("name").strip()
        return [named.get("\\All"), "INBOX", named.get("\\Junk")]

    def wait(self, to, kind, after, timeout=180):
        deadline = time.time() + timeout
        imap = imaplib.IMAP4_SSL(self.host, self.port, timeout=30)
        imap.login(self.user, self.password)
        gmail = b"X-GM-EXT-1" in b" ".join(imap.capabilities) if isinstance(imap.capabilities[0], bytes) else \
            "X-GM-EXT-1" in imap.capabilities
        try:
            folders = [f for f in self._folders(imap) if f]
            while time.time() < deadline:
                for folder in folders:
                    if imap.select(folder, readonly=True)[0] != "OK":
                        continue
                    if gmail:
                        typ, data = imap.search(None, "X-GM-RAW", f'"to:{to} newer_than:1d"')
                    else:
                        typ, data = imap.search(None, f'(TO "{to}")')
                    numbers = (data[0] or b"").split() if typ == "OK" and data else []
                    for number in reversed(numbers[-20:]):
                        typ, parts = imap.fetch(number, "(BODY.PEEK[])")
                        raw = next((p[1] for p in parts or [] if isinstance(p, tuple)), b"")
                        message = Received(raw, f"real mailbox, folder {folder.strip(chr(34))}")
                        if re.search(SUBJECTS[kind], message.subject) and message.date >= after - 5:
                            return message
                time.sleep(4)
        finally:
            try:
                imap.logout()
            except Exception:  # noqa: BLE001
                pass
        raise AssertionError(f"no {kind} email for {mask(to)} within {timeout}s")


# ---- PDF and QR ---------------------------------------------------------------------------------------------------

def qr_from_pdf(data):
    import pypdfium2
    import zxingcpp

    pdf = pypdfium2.PdfDocument(data)
    image = pdf[0].render(scale=4).to_pil()
    results = zxingcpp.read_barcodes(image)
    return [r.text for r in results if r.format == zxingcpp.BarcodeFormat.QRCode]


def check_pdf(data, cert_id, verify_base):
    assert data[:5] == b"%PDF-", "not a PDF"
    codes = qr_from_pdf(data)
    expected = f"{verify_base}?id={cert_id}"
    assert codes == [expected], f"QR code {codes!r} != {expected!r}"
    return expected


# ---- The journey --------------------------------------------------------------------------------------------------

class Run:
    def __init__(self, out):
        self.out, self.steps, self.started = out, [], time.time()

    def step(self, name, **details):
        self.steps.append({"step": name, "ok": True, "seconds": round(time.time() - self.started, 1), **details})
        print(f"  OK  {name}" + (f"  {details}" if details else ""), flush=True)

    def save(self, ok, error=""):
        report = {"ok": ok, "error": error, "steps": self.steps, "seconds": round(time.time() - self.started, 1)}
        (self.out / "report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")


def at(page, route):
    expect(page).to_have_url(re.compile(rf"#/{route}$"), timeout=30_000)


def submit(page):
    page.locator("main form button[type=submit]").first.click()


def do_interaction(page, interaction):
    task = page.locator(".task")
    if interaction["type"] == "spot":
        for item in interaction["items"]:
            if item.get("risk"):
                page.locator(f"[data-key='{item['key']}']").click()
    elif interaction["type"] == "choose":
        right = next(o for o in interaction["options"] if o.get("correct"))
        task.locator(f".choice[data-key='{right['key']}']").click()
    else:
        for item in interaction["items"]:
            task.locator(f".step[data-key='{item['key']}']").click()


def answer(page, wrong=()):
    for index, question in enumerate(CONTENT["questions"]):
        at(page, f"question/{index + 1}")
        right = question["answer"]
        key = next(k for k in question["en"]["options"] if k != right) if index in wrong else right
        page.locator(f".choices .choice[data-option='{key}']").click()
        expect(page.locator(".feedback")).to_be_visible()
        page.locator(".question .actions .btn").click()
    at(page, "result")


def download(page, button, path):
    with page.expect_download(timeout=60_000) as info:
        button.click()
    info.value.save_as(path)
    return path.read_bytes()


def sign_in_with_code(page, mailbox, address, run, label):
    # The API allows one code per address a minute (the app shows a countdown); a person on a second device waits.
    wait = 62 - (time.time() - getattr(run, "last_code", 0))
    if wait > 0:
        time.sleep(wait)
    page.goto(f"{run.frontend}#/start")
    after = run.last_code = time.time()
    page.fill("#email", address)
    submit(page)
    at(page, "code")
    message = mailbox.wait(address, "code", after)
    code = CODE.search(message.text).group(0)
    run.step(f"{label}: code email arrived", where=message.where, after_s=round(message.date - after, 1)
             if message.date else None, subject=message.subject)
    return code


def journey(args, run, mailbox, address, verify_base):
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel=args.channel)
        context = browser.new_context(viewport={"width": 1280, "height": 860}, locale="en-GB", accept_downloads=True)
        page = context.new_page()
        console_errors = []
        page.on("console", lambda m: console_errors.append(m.text) if m.type == "error" else None)

        page.goto(f"{run.frontend}?lang=en")
        expect(page.locator(".landing")).to_be_visible(timeout=30_000)
        api_base = json.loads(urllib.request.urlopen(f"{run.frontend}api.json?v={int(time.time())}").read())["api_base"]
        health = urllib.request.urlopen(api_base.rsplit("/api/v1", 1)[0] + "/healthz", timeout=20).status
        run.step("public site and API reachable", site=run.frontend, api=api_base, healthz=health)

        # 1. Register: wrong code first, then the emailed one.
        code = sign_in_with_code(page, mailbox, address, run, "registration")
        page.fill("#code", "000000" if code != "000000" else "111111")
        expect(page.locator("#code-error")).to_be_visible()
        page.fill("#code", code)
        at(page, "welcome")
        page.fill("#name", "Public Check")
        submit(page)
        at(page, "intro")
        run.step("registration confirmed with the emailed code (a wrong code was refused first)")
        page.locator("main .actions a.btn").click()

        # 2. Pauses, then the questions: failed once, then passed.
        for n, scene in enumerate(CONTENT["scenes"], start=1):
            at(page, f"pause/{n}")
            page.locator(".pause-btn").click()
            expect(page.locator(".task")).to_be_visible()
            do_interaction(page, scene["en"]["interaction"])
            expect(page.locator(".keep")).to_be_visible()
            page.locator(".keep .btn").click()
        run.step("five pauses completed")
        at(page, "questions")
        page.locator("main .actions a.btn").click()
        answer(page, wrong=(0, 1))
        expect(page.locator(".result-figure")).to_contain_text("3 of 5")
        run.step("questions failed once: the server scored 3 of 5")
        page.locator("main .actions a.btn").click()
        answer(page)
        expect(page.locator(".result-figure")).to_contain_text("5 of 5")
        run.step("questions passed: the server scored 5 of 5")
        page.locator("main .actions a.btn").click()

        # 3. The certificate, both PDFs, and the QR code in each.
        at(page, "certificate")
        expect(page.locator("main .lead").first).to_contain_text(CERT_ID, timeout=30_000)
        cert_id = CERT_ID.search(page.locator("main .lead").first.inner_text()).group(0)
        expect(page.locator(".cert-preview img")).to_be_visible(timeout=30_000)
        page.screenshot(path=str(run.out / "certificate.png"), full_page=True)
        buttons = page.locator(".cert-actions .btn")
        for index, lang in enumerate(("ar", "en")):
            data = download(page, buttons.nth(index), run.out / f"certificate-{cert_id}-{lang}.pdf")
            url = check_pdf(data, cert_id, verify_base)
            run.step(f"certificate PDF ({lang}) downloaded; its QR code decodes to the verify address",
                     bytes=len(data), qr=url)
        fresh = browser.new_context(locale="en-GB")
        verify = fresh.new_page()
        verify.goto(f"{verify_base}?id={cert_id}&lang=en")
        expect(verify.locator(".verdict.valid")).to_be_visible(timeout=30_000)
        expect(verify.locator(".verdict")).to_contain_text("Public Check")
        verify.screenshot(path=str(run.out / "verify-valid.png"), full_page=True)
        run.step("the QR address opens public verification in a fresh browser: valid, holder's name shown",
                 cert_id=cert_id)
        verify.goto(f"{verify_base}?id=PA-ZZZZ-ZZZZ-ZZZ1&lang=en")
        expect(verify.locator(".verdict.invalid")).to_be_visible(timeout=30_000)
        run.step("an unknown certificate number is reported as not found")
        fresh.close()

        # 4. The certificate email with the PDF attached.
        message = mailbox.wait(address, "certificate", run.started)
        pdfs = [a for a in message.attachments if a[1] == "application/pdf"]
        assert pdfs, "the certificate email has no PDF attached"
        check_pdf(pdfs[0][2], cert_id, verify_base)
        assert cert_id in message.subject
        run.step("certificate email arrived with the PDF attached (QR checked)", where=message.where,
                 attachment=pdfs[0][0], subject=message.subject)
        context.close()

        # 5. Sign-in on a second device: a new code, the same certificate.
        second = browser.new_context(viewport={"width": 390, "height": 844}, locale="en-GB", accept_downloads=True)
        page = second.new_page()
        code = sign_in_with_code(page, mailbox, address, run, "second-device sign-in")
        page.fill("#code", code)
        at(page, "welcome")
        expect(page.locator("main h1")).to_contain_text("Welcome back, Public Check")  # no name asked again
        page.locator("main a.btn").click()
        at(page, "certificate")
        expect(page.locator("main .lead").first).to_contain_text(cert_id, timeout=30_000)
        data = download(page, page.locator(".cert-actions .btn").nth(1), run.out / "second-device-en.pdf")
        check_pdf(data, cert_id, verify_base)
        run.step("second device: signed in with the new code, same certificate, PDF downloaded")
        second.close()

        # 6. Retrieval by emailed link on a third device.
        third = browser.new_context(locale="en-GB", accept_downloads=True)
        page = third.new_page()
        page.goto(f"{run.frontend}#/retrieve")
        after = time.time()
        page.fill("#retrieve-email", address)
        submit(page)
        expect(page.locator(".notice--good")).to_be_visible(timeout=30_000)
        message = mailbox.wait(address, "link", after)
        link = next(m for m in re.findall(r"https?://\S+", message.text) if "#/download/" in m)
        assert link.startswith(run.frontend), link
        run.step("retrieval email arrived with a download link", where=message.where)
        page.goto(link)
        at(page, "download")
        expect(page.locator("main .lead").first).to_contain_text(cert_id, timeout=30_000)
        data = download(page, page.locator(".cert-actions .btn").nth(0), run.out / "retrieved-ar.pdf")
        check_pdf(data, cert_id, verify_base)
        run.step("third device: the emailed link opened the certificate and the PDF downloaded")
        third.close()
        browser.close()
        # The deliberate wrong code is answered 400 by the API, which the browser logs; anything else is reported.
        unexpected = [e for e in console_errors if "status of 400" not in e]
        expected = len(console_errors) - len(unexpected)
        run.step("browser console clean apart from the deliberate wrong code (HTTP 400)" if not unexpected else
                 "browser console errors during the journey", expected_400=expected, unexpected=unexpected[:5])
        return cert_id


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--frontend", default="https://mohammederror.github.io/EDit/preview/")
    parser.add_argument("--mailbox", choices=["imap", "mailpit"], default="imap")
    parser.add_argument("--mailpit", default="http://127.0.0.1:8027")
    parser.add_argument("--env", default=str(ROOT / ".env.public"))
    parser.add_argument("--to", help="address to register (default: a plus-address of the relay account)")
    parser.add_argument("--channel", default="msedge")
    args = parser.parse_args()

    env = read_env(args.env)
    verify_base = env.get("CERTIFICATE_VERIFY_BASE_URL", f"{args.frontend}verify/")
    if args.mailbox == "imap":
        user, password = env.get("EMAIL_HOST_USER", ""), env.get("EMAIL_HOST_PASSWORD", "")
        host = env.get("EMAIL_RELAY_IMAP_HOST", "")
        if not (user and password and host) or env.get("EMAIL_HOST") == "postal-smtp":
            sys.exit("No real relay in the env file (run: deploy\\pc\\academy.cmd email-relay -Public).")
        mailbox = Imap(host, env.get("EMAIL_RELAY_IMAP_PORT", "993"), user, password)
        local, _, domain = user.partition("@")
        address = args.to or f"{local}+pause-{secrets.token_hex(3)}@{domain}"
    else:
        mailbox = Mailpit(args.mailpit)
        address = args.to or f"public-check-{secrets.token_hex(3)}@example.test"

    out = ROOT / "build" / "public-check" / time.strftime("%Y%m%d-%H%M%S")
    out.mkdir(parents=True, exist_ok=True)
    run = Run(out)
    run.frontend = args.frontend
    print(f"Public check of {args.frontend} as {mask(address)} ({'REAL mailbox' if mailbox.real else 'local sandbox'})")
    try:
        cert_id = journey(args, run, mailbox, address, verify_base)
    except Exception as exc:  # noqa: BLE001 - recorded in the report, then re-raised for the exit code
        run.save(False, f"{type(exc).__name__}: {exc}")
        print(f"FAILED: {type(exc).__name__}: {exc}\nReport: {out / 'report.json'}")
        raise
    run.save(True)
    print(f"PASSED ({'real email' if mailbox.real else 'sandbox email'}): certificate {cert_id}. Report: {out / 'report.json'}")


if __name__ == "__main__":
    main()
