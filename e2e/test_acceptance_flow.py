"""Acceptance flow in a real browser, in order.

The public journey: anyone opens Pause, registers with their own email, confirms it with the emailed code (after a
wrong one), names their certificate, goes through the five pauses with real clicks (pause, spot, choose, order;
including mistakes), fails the questions once, reviews and retries, and receives their certificate. Anyone verifies
it; the holder signs in again on a second device and retrieves it by an emailed link on a third; expired sessions,
an unreachable API and tampered links are handled.

The admin journey (the same codebase's local console): sign in, import a roster and invite it, review results, read
the email log (masked, no codes), reissue a certificate, remind those who have not finished, and check the audit log.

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
CERT_ID = re.compile(r"PA-[0-9A-Z]{4}-[0-9A-Z]{4}-[0-9A-Z]{4}")


@pytest.fixture(scope="module")
def people(run_id):
    return {
        "reem": {"name": "ريم التجربة", "email": f"e2e-{run_id}-reem@example.test", "lang": "ar"},
        "sam": {"name": "Sam Test", "email": f"e2e-{run_id}-sam@example.test", "lang": "en"},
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


def register(page, mailpit, person, *, mistakes=False, too_soon=False):
    """From the landing page through the emailed code. Returns once the code is accepted."""
    page.locator(".landing .actions a.btn").click()
    at(page, "start")
    if mistakes:
        submit(page)
        expect(page.locator("#email-error")).to_be_visible()
        page.fill("#email", "not-an-email")
        submit(page)
        expect(page.locator("#email-error")).to_be_visible()
        expect(page.locator("#email")).to_have_attribute("aria-invalid", "true")
        at(page, "start")
    seen = len(mailpit.of_kind(person["email"], "code"))
    page.fill("#email", person["email"])
    submit(page)
    if too_soon:
        # A new code within a minute of the last one is refused with a clear message; then the minute passes.
        expect(page.locator("#email-error")).to_be_visible()
        at(page, "start")
        end_resend_cooldown(person["email"])
        submit(page)
    at(page, "code")
    expect(page.locator("main .lead")).to_contain_text(person["email"])
    code = mailpit.new_code(person["email"], seen=seen)
    if mistakes:
        page.fill("#code", "000000" if code != "000000" else "111111")  # six digits submit on their own
        expect(page.locator("#code-error")).to_be_visible()
        at(page, "code")
        expect(page.locator("#code")).to_have_value("")
    page.fill("#code", code)


def name_certificate(page, name, *, mistakes=False):
    at(page, "welcome")
    if mistakes:
        page.fill("#name", "1")
        submit(page)
        expect(page.locator("#name-error")).to_be_visible()
    page.fill("#name", name)
    submit(page)
    at(page, "intro")
    page.locator("main .actions a.btn").click()


def do_interaction(page, interaction, *, mistakes):
    kind = interaction["type"]
    task = page.locator(".task")
    if kind == "spot":
        items = interaction["items"]
        safe = [item for item in items if not item.get("risk")]
        if mistakes and safe:  # a piece that is not a warning sign is explained, not counted
            page.locator(f"[data-key='{safe[0]['key']}']").click()
            expect(task.locator(".finds li.safe")).to_have_count(1)
        for item in items:
            if item.get("risk"):
                page.locator(f"[data-key='{item['key']}']").click()
    elif kind == "choose":
        options = interaction["options"]
        if mistakes:
            wrong = next(o for o in options if not o.get("correct"))
            task.locator(f".choice[data-key='{wrong['key']}']").click()
            expect(task.locator(".feedback.bad")).to_be_visible()
        right = next(o for o in options if o.get("correct"))
        task.locator(f".choice[data-key='{right['key']}']").click()
        expect(task.locator(".feedback.good")).to_be_visible()
    elif kind == "order":
        items = interaction["items"]
        if mistakes:
            task.locator(f".step[data-key='{items[-1]['key']}']").click()
            expect(task.locator(".error")).to_be_visible()
        for item in items:
            task.locator(f".step[data-key='{item['key']}']").click()
    else:
        raise AssertionError(f"unknown interaction {kind}")


def go_through_pauses(page, *, mistakes=False, check_layout=False, lang="en"):
    for n, scene in enumerate(SCENES, start=1):
        at(page, f"pause/{n}")
        expect(page.locator(".task")).to_be_hidden()
        if check_layout:
            no_sideways_scroll(page)
        page.locator(".pause-btn").click()
        expect(page.locator(".task")).to_be_visible()
        expect(page.locator(".pause-btn")).to_be_disabled()
        do_interaction(page, scene[lang]["interaction"], mistakes=mistakes)
        keep = page.locator(".keep")
        expect(keep).to_be_visible()
        expect(keep.locator("h2")).to_have_text(scene[lang]["headline"])
        if check_layout:
            no_sideways_scroll(page)
        keep.locator(".btn").click()


def answer_questions(page, *, wrong=(), from_intro=True):
    if from_intro:
        at(page, "questions")
        page.locator("main .actions a.btn").click()
    for index, question in enumerate(QUESTIONS):
        at(page, f"question/{index + 1}")
        choices = page.locator(".choices .choice")
        expect(choices.first).to_be_enabled()  # a new attempt never carries the previous answers
        right = question["answer"]
        key = next(k for k in question["en"]["options"] if k != right) if index in wrong else right
        page.locator(f".choices .choice[data-option='{key}']").click()
        feedback = page.locator(".feedback")
        expect(feedback).to_have_class(re.compile(r"\bbad\b" if index in wrong else r"\bgood\b"))
        expect(page.locator(f".choices .choice[data-option='{right}']")).to_have_class(re.compile("is-right"))
        page.locator(".question .actions .btn").click()
    at(page, "result")


def invitation_link(mailpit, person, kind="invitation"):
    message = mailpit.message(mailpit.wait_kind(person["email"], kind)[-1]["ID"])
    links = re.findall(r'href="([^"]+)"', message["HTML"])
    return next(html_lib.unescape(href) for href in links if html_lib.unescape(href).startswith(FRONTEND))


def certificate_on_screen(page, route="certificate"):
    at(page, route)
    lead = page.locator("main .lead").first
    expect(lead).to_contain_text(CERT_ID)  # the screen renders after the address changes
    cert_id = CERT_ID.search(lead.inner_text()).group(0)
    if route == "certificate":
        expect(page.locator(".cert-preview img")).to_be_visible(timeout=30_000)
    return cert_id


def download_pdf(page, button, expected_name):
    with page.expect_download() as info:
        button.click()
    download = info.value
    assert download.suggested_filename == expected_name
    assert Path(download.path()).read_bytes()[:5] == b"%PDF-"


def sign_out(page):
    page.locator(".site-header .header-actions .quiet-button:not(.lang-switch)").click()
    at(page, "")
    assert page.evaluate("sessionStorage.getItem('pause.session')") is None


# ---- The public journey -------------------------------------------------------------------------------------------

def test_reem_registers_fails_then_passes_in_arabic_on_a_phone(browser, people, mailpit, shared):
    reem = people["reem"]
    context = browser.new_context(**MOBILE, locale="ar-SA")
    page = context.new_page()
    page.goto(FRONTEND)
    expect(page.locator("html")).to_have_attribute("dir", "rtl")
    expect(page.locator("html")).to_have_attribute("lang", "ar")
    expect(page.locator(".pause-list li")).to_have_count(len(SCENES))
    no_sideways_scroll(page)
    shot(page, "mobile-ar-landing")

    register(page, mailpit, reem, mistakes=True)
    name_certificate(page, reem["name"], mistakes=True)
    mailpit.wait_kind(reem["email"], "welcome")
    go_through_pauses(page, mistakes=True, check_layout=True, lang="ar")

    # First attempt: two wrong answers, below the pass mark of 4 out of 5.
    answer_questions(page, wrong={0, 1})
    expect(page.locator(".review-list li").first).to_be_visible()
    no_sideways_scroll(page)
    shot(page, "mobile-ar-result-retry")
    page.locator(".review-list a").first.click()
    at(page, "pause/1")
    page.go_back()
    at(page, "result")
    page.locator("main .actions a.btn").click()
    answer_questions(page, from_intro=False)
    page.locator("main .actions a.btn").click()
    cert_id = certificate_on_screen(page)
    no_sideways_scroll(page)
    shot(page, "mobile-ar-certificate")
    download_pdf(page, page.locator(".cert-actions .btn[data-lang=ar]"), f"certificate-{cert_id}-ar.pdf")
    download_pdf(page, page.locator(".cert-actions .btn[data-lang=en]"), f"certificate-{cert_id}-en.pdf")
    expect(page.locator(".copy-row code")).to_contain_text(f"verify/?id={cert_id}")
    shared["reem_cert"] = cert_id
    shared["reem_page"] = page


def test_the_certificate_is_emailed_with_the_pdf(people, mailpit, shared):
    cert_id = shared["reem_cert"]
    message = mailpit.message(mailpit.wait_kind(people["reem"]["email"], "certificate")[-1]["ID"])
    assert cert_id in message["Subject"] and cert_id in message["Text"]
    assert "#/download/" in message["Text"]
    pdfs = [a for a in message["Attachments"] if a["FileName"].endswith(".pdf")]
    assert [a["FileName"] for a in pdfs] == [f"certificate-{cert_id}-ar.pdf"]
    assert mailpit.part(message["ID"], pdfs[0]["PartID"])[:5] == b"%PDF-"


def test_anyone_can_verify_the_certificate(browser, people, shared):
    page = browser.new_context(**DESKTOP, locale="en-GB").new_page()
    page.goto(f"{FRONTEND}verify/?id={shared['reem_cert'].lower().replace('-', '')}")
    verdict = page.locator(".verify-result .verdict")
    expect(verdict).to_have_class(re.compile(r"\bvalid\b"))
    expect(verdict).to_contain_text(people["reem"]["name"])
    expect(verdict).to_contain_text(shared["reem_cert"])
    expect(page.locator("main")).not_to_contain_text(people["reem"]["email"])
    shot(page, "desktop-verify-valid")

    page.fill("#certificate-id", "not a number")
    page.locator("main form button[type=submit]").click()
    expect(page.locator("#certificate-id-error")).to_be_visible()
    page.goto(f"{FRONTEND}verify/?id=PA-ZZZZ-ZZZZ-ZZZ1")
    expect(page.locator(".verify-result .verdict")).to_have_class(re.compile(r"\binvalid\b"))


def test_sam_passes_in_english_with_reduced_motion(browser, people, mailpit, shared):
    sam = people["sam"]
    page = browser.new_context(**DESKTOP, locale="en-GB", reduced_motion="reduce").new_page()
    page.goto(FRONTEND)
    expect(page.locator("html")).to_have_attribute("dir", "ltr")
    register(page, mailpit, sam)
    name_certificate(page, sam["name"])
    at(page, "pause/1")
    page.locator(".pause-btn").click()
    expect(page.locator(".paused-banner")).to_be_visible()  # the static stand-in for the full-screen sweep
    expect(page.locator(".sweep")).to_have_count(0)
    page.reload()
    go_through_pauses(page)
    answer_questions(page)
    page.locator("main .actions a.btn").click()
    shared["sam_cert"] = certificate_on_screen(page)
    shot(page, "desktop-en-certificate")


def test_reem_signs_in_again_on_another_device(browser, people, mailpit, shared):
    reem = people["reem"]
    page = browser.new_context(**DESKTOP, locale="en-GB").new_page()
    page.goto(FRONTEND)
    register(page, mailpit, reem, too_soon=True)
    at(page, "welcome")
    expect(page.locator("main h1")).to_contain_text(reem["name"])  # welcome back, no name asked
    page.locator("main .actions a.btn").click()
    assert certificate_on_screen(page) == shared["reem_cert"]
    download_pdf(page, page.locator(".cert-actions .btn[data-lang=en]"), f"certificate-{shared['reem_cert']}-en.pdf")
    assert len(mailpit.of_kind(reem["email"], "welcome")) == 1  # welcomed once, on the first confirmation
    shot(page, "desktop-en-certificate-second-device")


def test_the_holder_retrieves_the_certificate_by_email_link(browser, people, mailpit, shared):
    reem = people["reem"]
    page = browser.new_context(**MOBILE, locale="en-GB").new_page()
    page.goto(f"{FRONTEND}#/retrieve")
    page.fill("#retrieve-email", reem["email"])
    submit(page)
    expect(page.locator(".notice--good")).to_be_visible()
    message = mailpit.message(mailpit.wait_kind(reem["email"], "link")[-1]["ID"])
    link = next(m for m in re.findall(r"https?://\S+", message["Text"]) if "#/download/" in m)
    assert link.startswith(FRONTEND)

    page.goto(link)
    at(page, "download")  # the token leaves the address bar
    assert certificate_on_screen(page, route="download") == shared["reem_cert"]
    download_pdf(page, page.locator(".cert-actions .btn[data-lang=ar]"), f"certificate-{shared['reem_cert']}-ar.pdf")
    shot(page, "mobile-en-download-by-link")

    page.goto(link[:-4] + "AAAA")
    expect(page.locator(".state-screen h1")).to_be_visible()
    expect(page.locator(".state-screen a.btn[href='#/retrieve']")).to_be_visible()

    # An unknown address gets the same answer: the page never reveals who has a certificate.
    page.goto(f"{FRONTEND}#/retrieve")
    page.fill("#retrieve-email", f"nobody-{reem['email']}")
    submit(page)
    expect(page.locator(".notice--good")).to_be_visible()


def test_an_expired_session_and_an_unreachable_api_are_explained(browser, shared):
    page = browser.new_context(**DESKTOP, locale="en-GB").new_page()
    page.goto(FRONTEND)
    # A stored token the server no longer accepts; replaceState changes the address without routing first.
    page.evaluate("sessionStorage.setItem('pause.session', 'expired-or-forged'); history.replaceState(null, '', '#/certificate')")
    page.reload()
    expect(page.locator(".state-screen")).to_be_visible()
    expect(page.locator(".state-screen .btn")).to_be_visible()
    assert page.evaluate("sessionStorage.getItem('pause.session')") is None

    page.route(re.compile(r".*/api/v1/.*"), lambda route: route.abort())
    page.goto(f"{FRONTEND}#/start")
    page.fill("#email", "e2e-unreachable@example.test")
    submit(page)
    expect(page.locator(".state-screen.warn")).to_be_visible()
    expect(page.locator(".state-screen .meta-line")).to_contain_text(re.compile(r"\d:\d\d"))
    page.unroute(re.compile(r".*/api/v1/.*"))
    page.locator(".state-screen .btn").click()
    at(page, "start")
    expect(page.locator("#email")).to_be_visible()


def test_signing_out_ends_the_session(people, shared):
    page = shared.pop("reem_page")
    sign_out(page)
    page.goto(f"{FRONTEND}#/certificate")
    expect(page).not_to_have_url(re.compile(r"#/certificate$"))
    # A participant has no access to the management console.
    page.goto(f"{SERVER}/manage/")
    expect(page).to_have_url(re.compile(r"/accounts/login/"))


# ---- Admin: sign in, roster and invitation --------------------------------------------------------------------------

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


def test_admin_imports_a_roster(shared, people, units, run_id):
    page = shared["admin"]
    roster = [people["omar"], people["lina"]]
    rows = ["Full name,Email,Language,Department,Branch,Status"]
    rows += [f"{p['name']},{p['email']},{p['lang']},{units['department']},{units['branch']},active" for p in roster]
    page.goto(f"{SERVER}/manage/employees/import/")
    page.set_input_files("input[type=file][name=file]", files=[{
        "name": "roster.csv", "mimeType": "text/csv", "buffer": ("\n".join(rows) + "\n").encode("utf-8"),
    }])
    page.locator("form[enctype='multipart/form-data'] button[type=submit]").click()
    expect(page).to_have_url(re.compile(r"/manage/employees/import/\d+/$"))
    page.locator("button[name=apply]").click()
    page.goto(f"{SERVER}/manage/employees/?q={run_id}")
    for person in roster:
        expect(page.get_by_text(person["email"])).to_be_visible()
    shot(page, "admin-employees")


def test_admin_sends_an_invitation(shared, admin, people, units, mailpit, run_id):
    page = shared["admin"]
    page.goto(f"{SERVER}/manage/campaigns/new/?kind=invitation")
    page.fill("#id_name", f"E2E invitation {run_id}")
    page.select_option("#id_audience", "departments")
    page.get_by_label(units["department"], exact=True).check()
    page.locator("form:has(#id_name) button[type=submit]").click()
    expect(page).to_have_url(re.compile(r"/manage/campaigns/\d+/$"))
    campaign = page.url
    page.goto(f"{campaign}launch/")
    expect(page.locator(".stat__value").first).to_have_text("2")
    page.fill("#id_confirmed_count", "2")
    page.check("input[name=when][value=now]")
    page.locator("form:has(#id_confirmed_count) button[type=submit]").click()
    for person in ("omar", "lina"):
        mailpit.wait_kind(people[person]["email"], "invitation")


def test_an_invited_person_follows_the_link_and_passes(browser, people, mailpit, shared):
    lina = people["lina"]
    page = browser.new_context(**DESKTOP, locale="en-GB").new_page()
    page.goto(invitation_link(mailpit, lina))
    register(page, mailpit, lina)
    name_certificate(page, lina["name"])
    go_through_pauses(page)
    answer_questions(page)
    page.locator("main .actions a.btn").click()
    shared["lina_cert"] = certificate_on_screen(page)


# ---- Admin: results, email log, certificates, reminders, audit --------------------------------------------------

def test_admin_reviews_results_and_exports_them(shared, people, run_id):
    page = shared["admin"]
    page.goto(f"{SERVER}/manage/awareness/?q={run_id}")
    for person in ("lina",):
        expect(page.get_by_text(people[person]["email"]).first).to_be_visible()
    shot(page, "admin-results")
    with page.expect_download() as info:
        page.locator("a[href*='results.csv']").first.click()
    exported = Path(info.value.path()).read_text(encoding="utf-8-sig")
    assert people["lina"]["email"] in exported


def test_admin_email_log_is_masked_and_shows_honest_statuses(shared, people, mailpit):
    page = shared["admin"]
    page.goto(f"{SERVER}/manage/email-log/")
    main = page.locator("main")
    expect(main).to_be_visible()
    text = main.inner_text()
    for person in people.values():
        assert person["email"] not in text, "the email log shows a full address"
    newest_code = mailpit.new_code(people["sam"]["email"], seen=0)
    assert newest_code not in text, "the email log shows a sign-in code"
    shot(page, "admin-email-log")


def test_admin_reissues_a_certificate(shared, people, mailpit, browser, run_id):
    page = shared["admin"]
    old = shared["reem_cert"]
    page.goto(f"{SERVER}/manage/awareness/certificates/?q={old}")
    page.locator("a[href*='/participants/']").first.click()
    reissue = page.locator("form[action*='/reissue/']")
    reissue.locator("input[name=holder_name]").fill("ريم تجربة")
    reissue.locator("textarea[name=reason]").fill("E2E: corrected name")
    reissue.locator("button[type=submit]").click()
    expect(page.locator("main")).to_contain_text(re.compile(r"PA-(?!" + old[3:] + r")[0-9A-Z]{4}-"))
    new = next(code for code in CERT_ID.findall(page.locator("main").inner_text()) if code != old)

    # The replacement is emailed to the holder; the public page shows the old one as no longer valid.
    message = mailpit.message(mailpit.wait_kind(people["reem"]["email"], "reissued")[-1]["ID"])
    assert new in message["Subject"]
    viewer = browser.new_context(**DESKTOP, locale="en-GB").new_page()
    viewer.goto(f"{FRONTEND}verify/?id={old}")
    expect(viewer.locator(".verify-result .verdict")).to_have_class(re.compile(r"\binvalid\b"))
    expect(viewer.locator(".verify-result .verdict")).to_contain_text(new)
    shot(viewer, "desktop-verify-revoked")
    viewer.goto(f"{FRONTEND}verify/?id={new}")
    expect(viewer.locator(".verify-result .verdict")).to_have_class(re.compile(r"\bvalid\b"))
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
    assert mailpit.of_kind(people["lina"]["email"], "reminder") == []


def test_the_audit_log_records_the_admin_actions(shared, admin):
    page = shared["admin"]
    page.goto(f"{SERVER}/manage/audit/")
    expect(page.locator("main")).to_contain_text(admin["email"])
    shot(page, "admin-audit-log")
