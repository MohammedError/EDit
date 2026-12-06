"""Acceptance flow in a real browser, in order: an admin signs in, sets up the organisation, imports the roster and
sends an invitation; employees follow the emailed link, sign in with the emailed code, go through the five scenes,
fail and retry the assessment, and receive their certificate; anyone verifies it; the holder retrieves it on a
second device; the admin reviews results, reissues a certificate and sends a reminder to those who haven't finished.

Steps share state through the `shared` fixture, so run the whole file (pytest keeps file order).
"""

import html as html_lib
import re
from pathlib import Path

import pytest
from conftest import CONTENT, DESKTOP, FRONTEND, MOBILE, SERVER, end_resend_cooldown, shot
from playwright.sync_api import expect

QUESTIONS = CONTENT["questions"]
SCENES = CONTENT["scenes"]
CERT_ID = re.compile(r"EA-[0-9A-Z]{4}-[0-9A-Z]{4}-[0-9A-Z]{4}")


@pytest.fixture(scope="module")
def people(run_id):
    return {
        "reem": {"name": "ريم التجربة", "email": f"e2e-{run_id}-reem@example.test", "lang": "ar"},
        "omar": {"name": "Omar Test", "email": f"e2e-{run_id}-omar@example.test", "lang": "en"},
        "lina": {"name": "Lina Test", "email": f"e2e-{run_id}-lina@example.test", "lang": "en"},
    }


@pytest.fixture(scope="module")
def units(run_id):
    return {"department": f"E2E Dept {run_id}", "branch": f"E2E Branch {run_id}"}


def at(page, route):
    expect(page).to_have_url(re.compile(rf"#/{route}$"))


def no_sideways_scroll(page):
    overflow = page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
    assert overflow <= 1, f"page scrolls sideways by {overflow}px at {page.url}"


def submit(page):
    page.locator("main form button[type=submit]").first.click()


def sign_in(page, mailpit, person, *, name=None, wrong_code_first=False, too_soon=False):
    """From the welcome screen to the first screen after the code (the journey resumes where it left off)."""
    page.locator(".welcome .actions button").click()
    at(page, "name")
    page.fill("#name", name or person["name"])
    submit(page)
    at(page, "email")
    seen = len(mailpit.of_kind(person["email"], "code"))
    page.fill("#email", person["email"])
    submit(page)
    if too_soon:
        # A new code within a minute of the last one is refused with a clear message; then the minute passes.
        expect(page.locator("main [role=alert]")).to_be_visible()
        at(page, "email")
        end_resend_cooldown(person["email"])
        submit(page)
    at(page, "code")
    code = mailpit.new_code(person["email"], seen=seen)
    if wrong_code_first:
        page.fill("#code", "000000" if code != "000000" else "111111")
        submit(page)
        expect(page.locator(".field__error")).to_be_visible()
        at(page, "code")
    page.fill("#code", code)
    submit(page)


def go_through_scenes(page, *, check_layout=False):
    for n in range(1, len(SCENES) + 1):
        at(page, f"scene/{n}")
        expect(page.locator(".scene h1")).to_be_visible()
        if check_layout:
            no_sideways_scroll(page)
        page.locator(".scene__close .actions button").click()


def answer_questions(page, *, wrong=(), check_empty=False):
    for index, question in enumerate(QUESTIONS):
        at(page, f"question/{index + 1}")
        form = page.locator("form.question")
        if check_empty and index == 0:
            form.locator("button[type=submit]").click()
            expect(form.locator(".field__error")).to_be_visible()
        right = question["answer"]
        key = next(k for k in question["en"]["options"] if k != right) if index in wrong else right
        form.locator("label.choice", has=page.locator(f"input[value='{key}']")).click()
        form.locator("button[type=submit]").click()
        expect(form.locator(".feedback")).to_be_visible()
        expect(form.locator(".feedback")).to_have_class(
            re.compile("feedback--incorrect" if index in wrong else "feedback--correct"))
        form.locator(".actions button[type=button]").click()


def invitation_link(mailpit, person, kind="invitation"):
    message = mailpit.message(mailpit.wait_kind(person["email"], kind)[-1]["ID"])
    links = re.findall(r'href="([^"]+)"', message["HTML"])
    link = next(html_lib.unescape(href) for href in links if html_lib.unescape(href).startswith(FRONTEND))
    return link


def certificate_on_screen(page):
    at(page, "done")
    cert_id = page.locator(".certificate .meta bdi.mono").inner_text().strip()
    assert CERT_ID.fullmatch(cert_id), cert_id
    expect(page.locator(".certificate__frame img")).to_be_visible(timeout=30_000)
    return cert_id


def download_pdf(page, button, expected_name):
    with page.expect_download() as info:
        button.click()
    download = info.value
    assert download.suggested_filename == expected_name
    assert Path(download.path()).read_bytes()[:5] == b"%PDF-"


# ---- Admin: sign in and set up ------------------------------------------------------------------------------------

def test_admin_signs_in(browser, admin, shared):
    context = browser.new_context(**DESKTOP)
    page = context.new_page()
    page.on("dialog", lambda dialog: dialog.accept())  # the admin's "Are you sure?" confirmations
    page.goto(f"{SERVER}/manage/")
    expect(page).to_have_url(re.compile(r"/accounts/login/"))

    page.fill("#id_username", admin["email"])
    page.fill("#id_password", "not-the-password")
    page.locator("form:has(#id_password) button[type=submit]").click()
    expect(page).to_have_url(re.compile(r"/accounts/login/"))
    expect(page.locator("#id_password")).to_have_value("")

    page.fill("#id_password", admin["password"])
    page.locator("form:has(#id_password) button[type=submit]").click()
    expect(page).to_have_url(re.compile(r"/manage/$"))
    expect(page.locator("html")).to_have_attribute("dir", "rtl")
    shot(page, "admin-dashboard-ar")
    shared["admin"] = page


def test_admin_adds_a_department_and_a_branch(shared, units):
    page = shared["admin"]
    page.goto(f"{SERVER}/manage/employees/organisation/")
    for kind, name in units.items():
        form = page.locator("form[action$='/organisation/add/']")
        form.locator("select[name=kind]").select_option(kind)
        form.locator("input[name=name]").fill(name)
        form.locator("button[type=submit]").click()
        expect(page.get_by_text(name, exact=True).first).to_be_visible()


def test_admin_imports_the_roster(shared, people, units, run_id):
    page = shared["admin"]
    rows = ["Full name,Email,Language,Department,Branch,Status"]
    rows += [f"{p['name']},{p['email']},{p['lang']},{units['department']},{units['branch']},active"
             for p in people.values()]
    page.goto(f"{SERVER}/manage/employees/import/")
    page.set_input_files("input[type=file][name=file]", files=[{
        "name": "roster.csv", "mimeType": "text/csv", "buffer": ("\n".join(rows) + "\n").encode("utf-8"),
    }])
    page.locator("form[enctype='multipart/form-data'] button[type=submit]").click()
    expect(page).to_have_url(re.compile(r"/manage/employees/import/\d+/$"))
    shot(page, "admin-import-review")
    page.locator("button[name=apply]").click()

    page.goto(f"{SERVER}/manage/employees/?q={run_id}")
    for person in people.values():
        expect(page.get_by_text(person["email"])).to_be_visible()
    shot(page, "admin-employees")


def test_admin_edits_an_employee(shared, people, run_id):
    page = shared["admin"]
    page.goto(f"{SERVER}/manage/employees/?q={people['omar']['email']}")
    page.locator("a[href*='/edit/']").first.click()
    expect(page.locator("#id_full_name")).to_have_value(people["omar"]["name"])
    page.fill("#id_full_name", "Omar Tester")
    page.locator("form:has(#id_full_name) button[type=submit]").click()
    page.goto(f"{SERVER}/manage/employees/?q={run_id}")
    expect(page.get_by_text("Omar Tester")).to_be_visible()


def test_admin_sends_the_invitation(shared, admin, people, units, mailpit, run_id):
    page = shared["admin"]
    page.goto(f"{SERVER}/manage/campaigns/new/?kind=invitation")
    page.fill("#id_name", f"E2E invitation {run_id}")
    page.select_option("#id_audience", "departments")
    page.get_by_label(units["department"], exact=True).check()
    page.locator("form:has(#id_name) button[type=submit]").click()
    expect(page).to_have_url(re.compile(r"/manage/campaigns/\d+/$"))
    campaign = page.url

    # A test message to the admin's own inbox first.
    page.locator("form[action$='/test/'] button[type=submit]").click()
    mailpit.wait_kind(admin["email"], "invitation")

    page.goto(f"{campaign}launch/")
    expect(page.locator(".stat__value").first).to_have_text("3")
    page.fill("#id_confirmed_count", "3")
    page.check("input[name=when][value=now]")
    shot(page, "admin-campaign-launch")
    page.locator("form:has(#id_confirmed_count) button[type=submit]").click()
    for person in people.values():
        mailpit.wait_kind(person["email"], "invitation")
    page.goto(f"{campaign}messages/")
    shot(page, "admin-campaign-messages")


# ---- Employees ------------------------------------------------------------------------------------------------------

def test_reem_fails_then_passes_in_arabic_on_a_phone(browser, people, mailpit, shared):
    reem = people["reem"]
    context = browser.new_context(**MOBILE, locale="ar-SA")
    page = context.new_page()
    page.goto(invitation_link(mailpit, reem))
    expect(page.locator("html")).to_have_attribute("dir", "rtl")
    expect(page.locator("html")).to_have_attribute("lang", "ar")
    no_sideways_scroll(page)
    shot(page, "mobile-ar-welcome")

    sign_in(page, mailpit, reem, wrong_code_first=True)
    go_through_scenes(page, check_layout=True)

    # First attempt: two wrong answers, below the pass mark of 4 out of 5.
    answer_questions(page, wrong={0, 1}, check_empty=True)
    at(page, "result")
    expect(page.locator(".review li").first).to_be_visible()
    shot(page, "mobile-ar-result-retry")
    page.locator(".review a").first.click()
    expect(page).to_have_url(re.compile(r"#/scene/\d/review$"))
    page.locator(".scene__close .actions button").click()
    at(page, "result")
    page.locator("main .actions button").click()

    answer_questions(page)
    cert_id = certificate_on_screen(page)
    no_sideways_scroll(page)
    shot(page, "mobile-ar-certificate")
    download_pdf(page, page.locator(".certificate .actions button.button"), f"certificate-{cert_id}-ar.pdf")
    download_pdf(page, page.locator(".certificate .actions button.link-button").first, f"certificate-{cert_id}-en.pdf")
    shared["reem_cert"] = cert_id
    shared["reem_page"] = page


def test_the_certificate_is_emailed_with_the_pdf(people, mailpit, shared):
    cert_id = shared["reem_cert"]
    message = mailpit.message(mailpit.wait_kind(people["reem"]["email"], "certificate")[-1]["ID"])
    assert cert_id in message["Text"]
    pdfs = [a for a in message["Attachments"] if a["FileName"].endswith(".pdf")]
    assert [a["FileName"] for a in pdfs] == [f"certificate-{cert_id}-ar.pdf"]
    assert mailpit.part(message["ID"], pdfs[0]["PartID"])[:5] == b"%PDF-"


def test_anyone_can_verify_the_certificate(browser, people, shared):
    page = browser.new_context(**DESKTOP, locale="en-GB").new_page()
    page.goto(f"{FRONTEND}verify/?id={shared['reem_cert'].lower()}")
    verdict = page.locator(".verify-result .verdict")
    expect(verdict).to_have_class(re.compile("verdict--valid"))
    expect(verdict).to_contain_text(people["reem"]["name"])
    expect(verdict).to_contain_text(shared["reem_cert"])
    shot(page, "desktop-verify-valid")

    page.goto(f"{FRONTEND}verify/?id=EA-ZZZZ-ZZZZ-ZZZ1")
    expect(page.locator(".verify-result .verdict")).to_have_class(re.compile("verdict--missing"))


def test_the_holder_retrieves_the_certificate_on_another_device(browser, people, mailpit, shared):
    reem = people["reem"]
    page = browser.new_context(**DESKTOP, locale="en-GB").new_page()
    page.goto(FRONTEND)
    sign_in(page, mailpit, reem, name="Reem", too_soon=True)
    assert certificate_on_screen(page) == shared["reem_cert"]
    expect(page.locator("html")).to_have_attribute("dir", "ltr")
    download_pdf(page, page.locator(".certificate .actions button.button"), f"certificate-{shared['reem_cert']}-en.pdf")
    shot(page, "desktop-en-certificate-second-device")


def test_lina_passes_in_english_on_a_desktop(browser, people, mailpit, shared):
    lina = people["lina"]
    page = browser.new_context(**DESKTOP, locale="en-GB").new_page()
    page.goto(invitation_link(mailpit, lina))
    expect(page.locator("html")).to_have_attribute("dir", "ltr")
    sign_in(page, mailpit, lina)
    go_through_scenes(page)
    answer_questions(page)
    shared["lina_cert"] = certificate_on_screen(page)
    shot(page, "desktop-en-certificate")


def test_signing_out_ends_the_session(people, shared):
    page = shared.pop("reem_page")
    page.locator(".certificate .actions button.link-button").last.click()
    at(page, "")
    page.goto(f"{FRONTEND}#/done")
    expect(page).not_to_have_url(re.compile(r"#/done$"))
    assert page.evaluate("sessionStorage.getItem('ea.session')") is None
    # An employee has no access to the management area.
    page.goto(f"{SERVER}/manage/")
    expect(page).to_have_url(re.compile(r"/accounts/login/"))


# ---- Admin: results, certificates, reminders, audit ------------------------------------------------------------

def test_admin_reviews_results_and_exports_them(shared, people, run_id):
    page = shared["admin"]
    page.goto(f"{SERVER}/manage/awareness/?q={run_id}")
    for person in ("reem", "lina"):
        expect(page.get_by_text(people[person]["email"]).first).to_be_visible()
    shot(page, "admin-results")

    with page.expect_download() as info:
        page.locator("a[href*='results.csv']").first.click()
    exported = Path(info.value.path()).read_text(encoding="utf-8-sig")
    assert people["reem"]["email"] in exported and people["lina"]["email"] in exported

    page.locator("a[href*='/participants/']", has_text=people["reem"]["name"]).first.click()
    expect(page.get_by_text(shared["reem_cert"]).first).to_be_visible()
    shot(page, "admin-participant")


def test_admin_reissues_a_certificate(shared, people, mailpit, browser):
    page = shared["admin"]
    old = shared["reem_cert"]
    reissue = page.locator("form[action*='/reissue/']")
    reissue.locator("input[name=holder_name]").fill("ريم تجربة")
    reissue.locator("textarea[name=reason]").fill("E2E: corrected name")
    reissue.locator("button[type=submit]").click()
    expect(page.locator("main")).to_contain_text(re.compile(r"EA-(?!" + old[3:] + r")[0-9A-Z]{4}-"))
    new = next(code for code in CERT_ID.findall(page.locator("main").inner_text()) if code != old)

    # The replacement is emailed to the holder; the public page shows the old one as revoked.
    message = mailpit.message(mailpit.wait_kind(people["reem"]["email"], "certificate", count=2)[-1]["ID"])
    assert new in message["Text"]
    viewer = browser.new_context(**DESKTOP, locale="en-GB").new_page()
    viewer.goto(f"{FRONTEND}verify/?id={old}")
    expect(viewer.locator(".verify-result .verdict")).to_have_class(re.compile("verdict--revoked"))
    expect(viewer.locator(".verify-result .verdict")).to_contain_text(new)
    shot(viewer, "desktop-verify-revoked")
    viewer.goto(f"{FRONTEND}verify/?id={new}")
    expect(viewer.locator(".verify-result .verdict")).to_have_class(re.compile("verdict--valid"))
    expect(viewer.locator(".verify-result .verdict")).to_contain_text("ريم تجربة")
    shared["reem_cert"] = new


def test_admin_reminds_only_people_who_have_not_finished(shared, people, units, mailpit, run_id):
    page = shared["admin"]
    page.goto(f"{SERVER}/manage/campaigns/new/?kind=reminder")
    page.fill("#id_name", f"E2E reminder {run_id}")
    page.select_option("#id_audience", "departments")
    page.get_by_label(units["department"], exact=True).check()
    page.locator("form:has(#id_name) button[type=submit]").click()
    expect(page).to_have_url(re.compile(r"/manage/campaigns/\d+/$"))
    page.goto(f"{page.url}launch/")
    expect(page.locator(".stat__value").first).to_have_text("1")
    page.fill("#id_confirmed_count", "1")
    page.check("input[name=when][value=now]")
    page.locator("form:has(#id_confirmed_count) button[type=submit]").click()
    mailpit.wait_kind(people["omar"]["email"], "reminder")
    assert mailpit.of_kind(people["reem"]["email"], "reminder") == []
    assert mailpit.of_kind(people["lina"]["email"], "reminder") == []


def test_the_audit_log_records_the_admin_actions(shared, admin):
    page = shared["admin"]
    page.goto(f"{SERVER}/manage/audit/")
    expect(page.locator("main")).to_contain_text(admin["email"])
    shot(page, "admin-audit-log")
