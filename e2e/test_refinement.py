"""The refinement phase in a real browser: writing with "/", the live preview, covers, getting work back, inviting people,
certificates from passing to checking, results, and how the email looks. Runs on the Studio suite's own server.

    .venv\\Scripts\\python -m pytest -c e2e/pytest.ini e2e/test_refinement.py
"""

import re
import secrets

import pypdfium2
import pytest
import zxingcpp
from conftest import shot
from playwright.sync_api import expect
from test_learner import COURSE, WORDS, Learner, build_course
from test_studio import PASSWORD, SIZES, Author, manage_shell, no_sideways_scroll, scan, server  # noqa: F401


def look(page, name, sizes=SIZES):
    scan(page, name)
    before = page.viewport_size
    for size, (width, height) in sizes.items():
        page.set_viewport_size({"width": width, "height": height})
        no_sideways_scroll(page, f"{name} {size}")
        shot(page, f"new-{name.replace(' ', '-')}-{size}")
        if size == "mobile":
            scan(page, f"{name} {size}")
    page.set_viewport_size(before)


def test_writing_from_the_keyboard_with_the_preview_alongside(browser, server):  # noqa: F811
    author = Author(browser, server, "safety", "ar").sign_in().create(f"دورة {secrets.token_hex(2)}")
    author.first_lesson("درس تجريبي")
    page = author.page
    author.add("نص")
    page.keyboard.type("/خط")
    expect(page.locator(".slash__item")).to_have_count(1)
    scan(page, "slash menu")
    shot(page, "new-slash")
    page.keyboard.press("Enter")  # the empty text becomes steps
    expect(page.locator(".block")).to_have_count(1)
    expect(page.locator(".block")).to_have_attribute("data-kind", "steps")
    expect(page.locator(".block textarea").first).to_be_focused()
    page.keyboard.type("خطوة أولى")
    author.add("نص")
    page.keyboard.type("- بند أول")
    page.keyboard.press("Enter")
    page.keyboard.type("بند ثان")
    page.keyboard.press("Enter")
    page.keyboard.press("Enter")  # leaves the list
    page.keyboard.type("فقرة بعد القائمة")
    page.keyboard.press("Control+z")
    page.keyboard.press("Control+y")
    expect(page.locator(".rich__text li")).to_have_count(2)
    expect(page.locator(".rich__text > p")).to_have_text("فقرة بعد القائمة")
    author.saved()

    page.locator("#look").click()
    frame = page.frame_locator("#live iframe")
    expect(frame.locator(".learner h1")).to_have_text("درس تجريبي")
    expect(frame.locator(".prose li")).to_have_count(2)
    page.locator(".rich__text > p").click()
    page.keyboard.press("End")
    page.keyboard.type(" بعد التعديل")
    expect(frame.locator(".prose p")).to_have_text("فقرة بعد القائمة بعد التعديل")  # refreshed by the save alone
    scan(page, "live preview")
    shot(page, "new-live-preview")
    page.reload()
    expect(page.locator("#live iframe")).to_be_visible()  # remembered
    page.locator("#look").click()
    expect(page.locator("#live")).to_be_hidden()
    author.done()


def test_pasting_from_office_keeps_meaning_and_drops_styling(browser, server):  # noqa: F811
    author = Author(browser, server, "safety", "en").sign_in().create(f"Course {secrets.token_hex(2)}")
    author.first_lesson("Paste")
    author.add("Text")
    author.page.evaluate("""() => {
      const data = new DataTransfer();
      data.setData("text/html", '<b style="font-weight:normal;"><p style="margin:0"><span style="font-weight:700;color:red">Strong</span><span style="font-size:20pt"> plain</span></p><ul><li style="x:y"><p>One</p></li></ul></b><table><tr><td>Cell</td></tr></table>');
      document.activeElement.dispatchEvent(new ClipboardEvent("paste", { clipboardData: data, bubbles: true, cancelable: true }));
    }""")
    author.saved()
    author.page.reload()
    text = author.page.locator(".rich__text")
    expect(text.locator("strong")).to_have_text("Strong")
    expect(text.locator("li")).to_have_text("One")
    expect(text).to_contain_text("Cell")
    author.done()


def test_cover_trash_search_and_older_versions(browser, server):  # noqa: F811
    course = build_course(server, "en", f"History {secrets.token_hex(2)}")
    author = Author(browser, server, "gallery", "en").sign_in()
    page = author.page
    page.goto(f"{server}/studio/courses/{course}/#publish/cover")  # the cover is chosen at the review
    expect(page.locator("#check-cover")).to_have_attribute("open", "")
    page.locator("#check-cover .covers__item", has_text="Spiral").click()
    author.saved()
    expect(page.locator("#check-cover .facet__value")).to_have_text("Spiral")
    page.locator('#journey a[href="#identity"]').click()  # the poster beside the idea wears it too
    expect(page.locator(".poster__sheet")).to_have_class(re.compile("art--spiral"))
    look(page, "identity with artworks")
    page.goto(f"{server}/studio/")
    expect(page.locator("li", has_text="History").locator(".ledger__art svg")).to_have_attribute("data-art", "spiral")
    page.goto(f"{server}/studio/courses/{course}/#structure")
    page.locator(".lesson__open").nth(1).click()
    page.locator(".block .menu .icon").first.click()
    page.get_by_role("button", name="Delete").click()
    page.get_by_role("button", name="Close").click()
    page.goto(f"{server}/studio/courses/{course}/#trash")
    expect(page.locator(".trash li")).to_have_count(1)
    look(page, "trash")
    page.get_by_role("button", name=re.compile("Put back")).click()
    expect(page.locator(".block")).to_have_count(2)

    page.locator(".title-input").fill("Changed lesson title")
    author.saved()
    page.goto(f"{server}/studio/courses/{course}/#publish")
    page.get_by_role("button", name="Use as draft Version 1").click()
    scan(page, "confirming a restore")
    shot(page, "new-restore-version")
    page.get_by_role("button", name="Replace the draft").click()
    expect(page.locator(".lesson", has_text="Lesson two")).to_have_count(1)
    page.get_by_role("button", name="Bring back the previous draft").click()
    page.goto(f"{server}/studio/courses/{course}/#structure")
    expect(page.locator(".lesson__title").nth(1)).to_have_value("Changed lesson title")

    for n in range(8):
        manage_shell(server, COURSE + f'services.apply(author, {course!r}, "lesson.add", {{"title": "Extra {n}"}})')
    page.goto(f"{server}/studio/courses/{course}/#structure")
    page.reload()
    page.locator(".outline__search input").fill("extra 3")
    expect(page.locator(".lesson:visible")).to_have_count(1)
    page.locator(".outline__search input").fill("zzz")
    expect(page.locator(".outline__none")).to_be_visible()
    author.done()


@pytest.mark.parametrize("language", ["ar", "en"])
def test_from_passing_to_a_checked_certificate(browser, server, language, tmp_path):  # noqa: F811
    w = WORDS[language]
    title = f"{w['course']} {secrets.token_hex(2)}"
    course = build_course(server, language, title)
    manage_shell(server, COURSE + f'assign_all({course!r})')
    learner = Learner(browser, server, f"graduate-{language}", language).sign_in().enter()
    page = learner.page
    page.goto(f"{server}/learn/{course}/")
    page.locator(".cover .button").click()
    expect(page.locator(".rail a[aria-current]")).to_contain_text(w["lessons"][0])
    look(page, f"{language} lesson")
    page.locator(".onward .button").click()
    page.locator("[data-activity=question] input").nth(1).check()
    page.locator("[data-activity=question] button").click()
    expect(page.locator("[data-activity=question] .result")).to_have_attribute("data-passed", "true")
    page.locator(".onward .button").click()
    for n in range(2):
        with page.expect_response("**/answer/"):
            page.locator("[data-activity=checklist] input").nth(n).check()
    page.locator("[data-activity=acknowledgment] button").click()
    expect(page.locator("[data-activity=acknowledgment] .result")).not_to_be_empty()
    page.locator(".onward .button").click()
    expect(page.locator(".award")).to_be_visible()
    look(page, f"{language} award")

    with page.expect_download() as download:
        page.locator(".award .button").click()
    file = tmp_path / "certificate.pdf"
    download.value.save_as(file)
    sheet = pypdfium2.PdfDocument(file)[0].render(scale=2).to_pil()  # what a printer or a scanned print shows
    code = zxingcpp.read_barcodes(sheet.convert("L"))[0].text
    assert re.search(r"/check/AC-[0-9A-Z]{4}-[0-9A-Z]{4}-[0-9A-Z]{4}/$", code)
    fax = pypdfium2.PdfDocument(file)[0].render(scale=150 / 72).to_pil().convert("L").point(lambda v: 255 if v > 128 else 0)
    assert zxingcpp.read_barcodes(fax)[0].text == code  # still readable from a 150 dpi black-and-white copy

    visitor = Author(browser, server, "nobody", language)  # signed out, like anyone who scans the code
    visitor.page.goto(server + re.search(r"/check/.*", code)[0])
    expect(visitor.page.locator(".check__sheet")).to_contain_text(title)
    look(visitor.page, f"{language} check")
    visitor.page.goto(f"{server}/check/?number=AC-0000")
    expect(visitor.page.locator("[role=alert]")).to_be_visible()
    look(visitor.page, f"{language} check missing", {"mobile": SIZES["mobile"]})
    visitor.done()
    page.goto(f"{server}/learn/")
    look(page, f"{language} home with certificate")
    learner.done()


def test_results_and_the_restyled_administration(browser, server):  # noqa: F811
    title = f"نتائج {secrets.token_hex(2)}"
    course = build_course(server, "ar", title)
    manage_shell(server, COURSE + f"""
assign_all({course!r})
def take(name, answer):
    person, _ = Employee.objects.get_or_create(email=name + "@example.test", defaults={{"full_name": name.title() + " Sample"}})
    version = learning.find(person, {course!r})[0]
    for lesson in learning.lessons_of(version.snapshot):
        learning.open_lesson(person, {course!r}, lesson["id"])
        for block in lesson["blocks"]:
            if block["kind"] == "question":
                for _ in range(1 if answer == ["b"] else 3): learning.respond(person, {course!r}, block["id"], answer)
            elif block["kind"] == "checklist": learning.respond(person, {course!r}, block["id"], ["one", "two"])
            elif block["kind"] == "acknowledgment": learning.respond(person, {course!r}, block["id"], True)
take("passed", ["b"]); take("stuck", ["a"])
""")
    manage_shell(server, COURSE + f"""
user, _ = User.objects.get_or_create(email="manager@example.test", defaults={{"full_name": "Test Manager"}})
user.set_password({PASSWORD!r}); user.save(); user.groups.add(Group.objects.get(name="campaign_admin"))
""")
    for language in ("ar", "en"):
        manager = Author(browser, server, "manager", language)
        page = manager.page
        page.goto(f"{server}/accounts/login/")
        page.locator("#id_username").fill("manager@example.test")
        page.locator("#id_password").fill(PASSWORD)
        page.locator("main form .button").click()
        expect(page).to_have_url(re.compile("/manage/$"))
        look(page, f"{language} admin home")
        page.goto(f"{server}/manage/courses/")
        look(page, f"{language} results")
        page.locator("tbody a", has_text=title).click()
        look(page, f"{language} results course")
        page.locator("tbody a", has_text="Stuck").click()
        look(page, f"{language} results stuck")
        if language == "en":
            page.get_by_role("button", name=re.compile("Give one more attempt")).click()
            expect(page.get_by_role("button", name=re.compile("Give one more attempt"))).to_have_count(0)
        page.go_back() if language == "ar" else page.goto(f"{server}/manage/courses/{course}/")
        page.locator("tbody a", has_text="Passed").click()
        page.locator("details summary").first.click()
        look(page, f"{language} results person")
        for path in ("employees", "campaigns", "email-log", "audit"):
            assert page.goto(f"{server}/manage/{path}/").ok
            scan(page, f"{language} {path}")
            shot(page, f"new-{language}-admin-{path}")
        manager.done()


def test_the_messages_look_right_in_a_mail_program(browser, server):  # noqa: F811
    """The HTML as a mail program shows it: at two widths, with pictures blocked, and scanned for accessibility."""
    html = manage_shell(server, """
import base64, json
from apps.courses import mail
def one(kind, lang):
    course = {"title": {"ar": "دورة تجريبية لعرض الرسالة", "en": "Placeholder course in a message"}[lang], "goal": {"ar": "نص تجريبي يصف هدف الدورة.", "en": "Placeholder text describing a goal."}[lang],
              "facts": {"ar": ["3 دروس", "10 دقائق", "أكملها قبل نهاية 20 مايو 2035"], "en": ["3 lessons", "10 minutes", "Complete by the end of 20 May 2035"]}[lang], "dir": "rtl" if lang == "ar" else "ltr"}
    facts = [("رقم الشهادة" if lang == "ar" else "Certificate number", "AC-0000-SAMP-1E00", "ltr")] if kind == "course_passed" else ()
    message, _ = mail.compose(kind, lang, name={"ar": "اسم", "en": "Name"}[lang], url="https://example.test/learn/", facts=facts,
        course=course if kind not in ("course_passed", "sign_in", "notice") else None, values={"title": course["title"], "due": "20", "progress": {"ar": "أكملت 1 من 3 من دروسها.", "en": "You've done 1 of 3 lessons."}[lang], "minutes": 15,
        "resume": {"ar": "الدرس الثاني", "en": "Lesson two"}[lang], "score": 40, "mark": 60, "subject": {"ar": "إعلان تجريبي", "en": "Placeholder notice"}[lang],
        "again": {"ar": "يمكنك إعادة هذه الأسئلة.", "en": "You can take these questions again."}[lang]}, note={"ar": "كلمات تجريبية من المرسل.", "en": "Placeholder words from the sender."}[lang] if kind == "notice" else "")
    return message.html.replace("cid:academy-logo", "data:image/png;base64," + base64.b64encode(mail.logo()).decode())
print("E2E:" + json.dumps({f"{k}-{l}": one(k, l) for k in mail.COPY for l in ("ar", "en")}))
""")
    import json

    page = browser.new_page(viewport={"width": 720, "height": 900})
    for name, body in json.loads(html).items():
        page.set_viewport_size({"width": 720, "height": 900})
        page.set_content(body)
        scan_mail(page, name)
        shot(page, f"mail-{name}")
        page.set_viewport_size({"width": 375, "height": 800})
        no_sideways_scroll(page, f"mail {name}")
        shot(page, f"mail-{name}-phone")
    page.close()


def scan_mail(page, name):
    """Colour, names and structure. Page-level rules (landmarks, one h1 in main) don't apply inside a mail program."""
    from axe_playwright_python.sync_playwright import Axe

    found = Axe().run(page, options={"runOnly": {"type": "tag", "values": ["wcag2a", "wcag2aa", "wcag21aa", "wcag22aa"]}}).response["violations"]
    assert not found, (name, [(v["id"], v["nodes"][0]["target"]) for v in found])
