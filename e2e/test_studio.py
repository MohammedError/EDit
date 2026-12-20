"""The Studio in a real browser: the first milestone from sign-in to publishing, plus what must hold when things go
wrong (no connection, two windows, a closed tab), keyboard use, accessibility scans and layout at real sizes.

Runs on its own: starts a development server on a free port with a temporary SQLite database, so Docker is not needed.

    .venv\\Scripts\\python -m pytest -c e2e/pytest.ini e2e/test_studio.py

All course text is placeholder wording made up for the test. Accounts use random passwords that are never printed.
Set E2E_SCREENSHOTS=<directory> to save screenshots.
"""

import base64
import os
import re
import secrets
import socket
import subprocess
import sys
import time
import urllib.request

import pytest
from axe_playwright_python.sync_playwright import Axe
from conftest import ROOT, shot
from playwright.sync_api import expect

SIZES = {"desktop": (1440, 900), "laptop": (1180, 760), "tablet": (820, 1100), "mobile": (390, 844)}
AXE_TAGS = {"runOnly": {"type": "tag", "values": ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa", "best-practice"]}}
PIXEL = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg==")
PASSWORD = secrets.token_urlsafe(18)


@pytest.fixture(scope="session")
def server(tmp_path_factory):
    folder = tmp_path_factory.mktemp("studio")
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        port = probe.getsockname()[1]
    env = {**os.environ, "DJANGO_DEBUG": "true", "DJANGO_SECRET_KEY": "e2e-local-only", "LOCAL_NO_REDIS": "true",
           "DATABASE_URL": f"sqlite:///{(folder / 'studio.sqlite3').as_posix()}", "EMAIL_TEST_MODE": "true",
           "EMAIL_TEST_BACKEND": "django.core.mail.backends.locmem.EmailBackend", "STUDIO_E2E_PASSWORD": PASSWORD}
    manage = [sys.executable, "manage.py"]
    subprocess.run([*manage, "migrate", "-v", "0"], env=env, cwd=ROOT, check=True, capture_output=True)
    subprocess.run([*manage, "shell", "-c", """
import os
from django.contrib.auth.models import Group
from apps.accounts.models import User
for name in ("milestone", "safety", "gallery"):
    user = User.objects.create_user(email=f"{name}@example.test", password=os.environ["STUDIO_E2E_PASSWORD"], full_name="Test Author")
    user.groups.add(Group.objects.get(name="course_author"))
"""], env=env, cwd=ROOT, check=True, capture_output=True)
    log = open(folder / "server.log", "w", encoding="utf-8")
    process = subprocess.Popen([*manage, "runserver", f"127.0.0.1:{port}", "--noreload"], env=env, cwd=ROOT, stdout=log, stderr=log)
    url = f"http://127.0.0.1:{port}"
    for _ in range(80):
        try:
            urllib.request.urlopen(f"{url}/healthz", timeout=2)
            break
        except OSError:
            time.sleep(0.25)
    yield url
    process.terminate()
    process.wait(10)
    log.close()
    text = (folder / "server.log").read_text(encoding="utf-8", errors="replace")
    assert "Internal Server Error" not in text, text[-3000:]


class Author:
    """A signed-in author and the things they do."""

    def __init__(self, browser, server, name, language="ar", size="desktop"):
        self.server, self.language = server, language
        self.context = browser.new_context(viewport=dict(zip(("width", "height"), SIZES[size], strict=True)), reduced_motion="reduce")
        self.context.add_cookies([{"name": "academy_language", "value": language, "url": server}])
        self.page = self.open()
        self.name = name

    def open(self):
        page = self.context.new_page()
        page.set_default_timeout(8000)
        self.errors = getattr(self, "errors", [])
        page.on("pageerror", lambda e: self.errors.append(str(e)))
        page.on("console", lambda m: self.errors.append(m.text) if m.type == "error" and "Failed to load resource" not in m.text else None)
        return page

    def sign_in(self):
        self.page.goto(f"{self.server}/studio/")
        self.page.locator("#id_username").fill(f"{self.name}@example.test")
        self.page.locator("#id_password").fill(PASSWORD)
        self.page.locator("main form .button").click()
        expect(self.page).to_have_url(re.compile(r"/studio/$"))
        return self

    def create(self, title):
        self.page.locator("#new-title").fill(title)
        self.page.locator(".create .button").click()
        expect(self.page.locator(".start")).to_be_visible()
        return self

    def saved(self, page=None):
        expect((page or self.page).locator("#save")).to_have_attribute("data-state", "saved", timeout=10000)

    def first_lesson(self, title):
        self.page.locator(".start .adder input").fill(title)
        self.page.keyboard.press("Enter")
        expect(self.page.locator(".title-input")).to_have_value(title)

    def add(self, kind_label):
        count = self.page.locator(".block").count()
        self.page.locator(".canvas > .palette").get_by_role("button", name=kind_label, exact=True).click()
        expect(self.page.locator(".block")).to_have_count(count + 1)
        return self.page.locator(".block").last

    def done(self):
        self.context.close()
        assert not self.errors, self.errors


def scan(page, label):
    violations = Axe().run(page, options=AXE_TAGS).response["violations"]
    assert not violations, f"{label}: " + "; ".join(
        f"{v['id']} ({v['impact']}) {v['help']}: {[n['target'] for n in v['nodes']][:3]}" for v in violations)


def no_sideways_scroll(page, label):
    wide = page.evaluate("""() => document.documentElement.scrollWidth <= window.innerWidth ? null
      : [...document.querySelectorAll('body *')].filter((e) => { const b = e.getBoundingClientRect(); return b.width && (b.right > innerWidth + 1 || b.left < -1) && !e.closest('.sr-only, .skip'); }).slice(0, 4).map((e) => e.outerHTML.slice(0, 90))""")
    assert wide is None, f"{label} scrolls sideways: {wide}"


# ---- The first milestone, step by step ---------------------------------------------------------------------------

def test_the_first_milestone(browser, server):
    author = Author(browser, server, "milestone").sign_in()
    page = author.page
    expect(page.locator(".blank")).to_be_visible()
    page.locator(".create .button").click()  # the title is required
    expect(page).to_have_url(re.compile(r"/studio/$"))
    author.create("دورة تجريبية")
    author.first_lesson("الدرس الأول")

    # Course details
    page.locator(".outline__details").click()
    page.get_by_label("ما الذي سيستطيع الموظف فعله بعد الدورة؟").fill("هدف تجريبي")
    author.saved()

    # A module, and lessons typed one after another
    page.get_by_role("button", name="أضف وحدة").click()
    page.keyboard.type("الوحدة الثانية")
    page.keyboard.press("Enter")
    expect(page.locator(".module__title")).to_have_count(2)
    page.keyboard.press("Escape")
    page.locator(".module__title").first.fill("الوحدة الأولى")
    page.get_by_role("button", name="أضف درسًا").last.click()
    for title in ("الدرس الثاني", "الدرس الثالث"):
        page.keyboard.type(title)
        page.keyboard.press("Enter")
        expect(page.locator(".lesson", has_text=title)).to_be_visible()
        expect(page.locator("#outline .adder input")).to_be_focused()
        expect(page.locator("#outline .adder input")).to_have_value("")

    # Empty, editable elements in the first lesson, then text
    page.locator(".lesson a").first.click()
    text = author.add("نص")
    expect(text.locator(".rich__text")).to_be_focused()
    page.keyboard.type("نص تجريبي أول")
    steps = author.add("خطوات")
    expect(steps.locator("textarea").first).to_be_focused()
    page.keyboard.type("خطوة")
    page.keyboard.press("Enter")
    page.keyboard.type("خطوة تالية")
    author.saved()

    # Reorder: keyboard for the element, dragging for a lesson
    expect(page.locator(".block").nth(1)).to_have_attribute("data-kind", "steps")
    page.keyboard.press("Alt+ArrowUp")
    expect(page.locator(".block").nth(0)).to_have_attribute("data-kind", "steps")
    expect(page.locator("#live")).to_contain_text("الموضع 1")
    third = page.locator(".lesson", has_text="الدرس الثالث")
    third.hover()
    start, target = third.locator(".handle").bounding_box(), page.locator(".lesson", has_text="الدرس الأول").bounding_box()
    page.mouse.move(start["x"] + 8, start["y"] + 12)
    page.mouse.down()
    page.mouse.move(target["x"] + 60, target["y"] + 20, steps=8)
    page.mouse.move(target["x"] + 60, target["y"] + 2, steps=3)
    page.mouse.up()
    expect(page.locator(".lesson").first).to_contain_text("الدرس الثالث")
    author.saved()

    page.locator(".rich__text").click()
    shot(page, "milestone-editor")
    page.locator(".lesson").nth(1).hover()
    page.locator(".lesson").nth(1).locator(".menu .icon").click()
    shot(page, "milestone-menu")
    page.keyboard.press("Escape")

    # Close the page, come back, find everything
    address = page.url
    page.close()
    page = author.page = author.open()
    page.goto(f"{server}/studio/")
    expect(page.locator(".ledger li")).to_have_count(1)
    expect(page.locator(".ledger .mark")).to_have_count(3)
    shot(page, "milestone-list")
    page.locator(".ledger h2 a").click()
    expect(page.locator(".module__title").first).to_have_value("الوحدة الأولى")
    expect(page.locator(".lesson")).to_have_count(3)
    page.goto(address)
    expect(page.locator(".block").nth(0).locator("textarea").nth(1)).to_have_value("خطوة تالية")
    expect(page.locator(".block").nth(1).locator(".rich__text")).to_have_text("نص تجريبي أول")

    # Preview, as the employee will read it
    page.locator("#modes a", has_text="المعاينة").click()
    expect(page.locator(".learner h1")).to_have_text("الدرس الأول")
    expect(page.locator(".steps li")).to_have_count(2)
    page.locator(".preview-bar a").click()

    # Publishing review: each gap opens the place to fix it
    page.locator("#modes a", has_text="النشر").click()
    expect(page.locator(".todo a")).to_have_count(2)
    shot(page, "milestone-publish-review")
    page.locator(".todo a").first.click()
    expect(page.locator(".title-input")).to_have_value("الدرس الثالث")
    for title in ("الدرس الثالث", "الدرس الثاني"):
        page.locator(".lesson a", has_text=title).click()
        expect(page.locator(".title-input")).to_have_value(title)
        author.add("نص")
        page.keyboard.type("محتوى")
        author.saved()
    page.locator("#modes a", has_text="النشر").click()
    page.get_by_role("button", name="انشر الإصدار 1").click()
    expect(page.locator(".versions li")).to_have_count(1)
    expect(page.get_by_role("button", name=re.compile("انشر"))).to_have_count(0)
    author.done()


# ---- When things go wrong ----------------------------------------------------------------------------------------

@pytest.fixture
def writer(browser, server):
    author = Author(browser, server, "safety", "en").sign_in().create(f"Course {secrets.token_hex(3)}")
    author.first_lesson("Lesson")
    author.add("Text")
    author.page.keyboard.type("First")
    author.saved()
    yield author
    author.done()


def test_writing_offline_is_kept_and_sent_later(writer):
    page = writer.page
    writer.context.set_offline(True)
    page.locator(".rich__text").click()
    page.keyboard.press("End")
    page.keyboard.type(" and more")
    expect(page.locator("#save")).to_have_attribute("data-state", "offline")
    writer.context.set_offline(False)
    writer.saved()
    page.reload()
    expect(page.locator(".rich__text")).to_have_text("First and more")


def test_a_tab_that_closes_before_saving_loses_nothing(writer):
    page = writer.page
    page.evaluate("() => { window.fetch = () => Promise.reject(new TypeError()); }")  # nothing gets out, even while closing
    page.locator(".rich__text").click()
    page.keyboard.press("End")
    page.keyboard.type(" unsent")
    expect(page.locator("#save")).to_have_attribute("data-state", "offline")
    address = page.url
    page.close()  # no chance to save
    page = writer.page = writer.open()
    page.goto(address)
    expect(page.locator(".banner--calm")).to_be_visible()
    expect(page.locator(".rich__text")).to_have_text("First unsent")
    writer.saved()


@pytest.mark.parametrize(("choice", "kept"), [("Keep mine", "Window A"), ("Use the newer one", "Window B")])
def test_two_windows_never_overwrite_each_other_silently(writer, choice, kept):
    first, second = writer.page, writer.open()
    second.goto(first.url)
    second.locator(".rich__text").fill("Window B")
    writer.saved(second)
    first.locator(".rich__text").fill("Window A")
    expect(first.locator("#banners .banner")).to_be_visible()
    first.get_by_role("button", name=choice).click()
    expect(first.locator("#banners .banner")).to_have_count(0)
    writer.saved(first)
    expect(first.locator(".rich__text")).to_have_text(kept)
    first.reload()
    expect(first.locator(".rich__text")).to_have_text(kept)
    second.close()


def test_a_deletion_can_be_undone(writer):
    page = writer.page
    page.locator(".block .menu .icon").click()
    page.get_by_role("button", name="Delete").click()
    expect(page.locator(".block")).to_have_count(0)
    page.get_by_role("button", name="Undo").click()
    expect(page.locator(".rich__text")).to_have_text("First")


def test_pasted_markup_is_reduced_to_the_allowed_format(writer):
    page = writer.page
    page.locator(".rich__text").click()
    page.keyboard.press("Control+A")
    page.evaluate("""() => {
      const data = new DataTransfer();
      data.setData("text/html", '<h1 style="color:red">Title</h1><p onclick="x()">Body <b>bold</b><script>window.hit = 1</script></p><img src=x onerror="window.hit = 1">');
      document.activeElement.dispatchEvent(new ClipboardEvent("paste", { clipboardData: data, bubbles: true, cancelable: true }));
    }""")
    writer.saved()
    page.reload()
    html = page.locator(".rich__text").inner_html()
    assert re.sub(r"\s+", " ", html) == "<h3>Title</h3><p>Body <strong>bold</strong></p>"
    assert page.evaluate("() => window.hit") is None


def test_formatting_and_links(writer):
    page = writer.page
    page.locator(".rich__text").click()
    page.keyboard.press("Control+A")
    page.locator("[data-tool=bold]").click()
    expect(page.locator("[data-tool=bold]")).to_have_attribute("aria-pressed", "true")
    page.locator("[data-tool=link]").click()
    page.locator(".rich__link input").fill("javascript:alert(1)")
    page.keyboard.press("Enter")
    expect(page.locator(".rich__link .wrong")).not_to_be_empty()
    page.locator(".rich__link input").fill("https://example.test/")
    page.keyboard.press("Enter")
    writer.saved()
    page.reload()
    expect(page.locator(".rich__text a")).to_have_attribute("href", "https://example.test/")
    expect(page.locator(".rich__text strong")).to_have_text("First")


# ---- Every screen, both languages, four sizes --------------------------------------------------------------------

COPY = {
    "ar": {"course": "دورة تجريبية لعرض العناصر", "lesson": "درس فيه كل العناصر", "goal": "نص تجريبي يصف هدف الدورة في سطر أو سطرين.", "text": "فقرة تجريبية لقياس شكل النص الطويل وتباعد السطور في صفحة القراءة، وهي مكتوبة للاختبار وحده وستُحذف معه.", "short": "نص تجريبي"},
    "en": {"course": "Placeholder course with every element", "lesson": "A lesson with every element", "goal": "Placeholder text describing a goal in a line or two.", "text": "A placeholder paragraph for judging line length and spacing on the reading page. It exists only for this test.", "short": "Placeholder"},
}
KINDS = {"ar": ["نص", "صورة", "ملف", "تنبيه", "خطوات", "تفاصيل", "فاصل", "سؤال", "قائمة تحقق", "إقرار"],
         "en": ["Text", "Image", "File", "Notice", "Steps", "Details", "Divider", "Question", "Checklist", "Acknowledgment"]}


@pytest.mark.parametrize("language", ["ar", "en"])
def test_every_element_and_screen(browser, server, language, tmp_path):
    author = Author(browser, server, "gallery", language)
    page, words = author.page, COPY[language]
    page.goto(f"{server}/accounts/login/")
    scan(page, "sign-in")
    for size, (width, height) in SIZES.items():
        page.set_viewport_size({"width": width, "height": height})
        no_sideways_scroll(page, f"sign-in {size}")
        shot(page, f"{language}-signin-{size}")
    page.set_viewport_size(dict(zip(("width", "height"), SIZES["desktop"], strict=True)))
    author.sign_in()
    scan(page, "empty list")
    shot(page, f"{language}-list-empty")
    author.create(words["course"])
    page.locator("#new-title, .start .adder input").first.wait_for()
    scan(page, "new course")
    shot(page, f"{language}-start")
    author.first_lesson(words["lesson"])
    scan(page, "empty lesson")
    shot(page, f"{language}-lesson-empty")
    picture, document = tmp_path / "a.png", tmp_path / "a.pdf"
    picture.write_bytes(PIXEL)
    document.write_bytes(b"%PDF-1.4 placeholder")
    for label in KINDS[language]:
        block = author.add(label)
        kind = block.get_attribute("data-kind")
        if kind in {"text", "notice"}:
            page.keyboard.type(words["text"])
        elif kind in {"image", "file"}:
            block.locator("input[type=file]").set_input_files(str(picture if kind == "image" else document))
            block.locator(".upload--done").wait_for()
            if kind == "image":
                block.locator("textarea").fill(words["short"])
        elif kind == "details":
            block.locator("input").first.fill(words["short"])
            block.locator(".rich__text").fill(words["text"])
        elif kind == "question":
            block.locator("textarea").first.fill(words["short"])
            for n in range(2):  # an answer's comment field appears while it has focus
                block.locator(".option").nth(n).locator("textarea").first.fill(words["short"])
            block.locator(".option .row__mark input").nth(1).check()
            block.locator("summary").click()
            block.get_by_label(("التفسير" if language == "ar" else "Explanation"), exact=False).fill(words["text"])
        elif kind != "divider":
            for area in block.locator("textarea").all():
                area.fill(words["short"])
        author.saved()
    assert [t for t in page.locator(".block__issues").all_text_contents() if t] == []
    expect(page.locator(".lesson .mark")).to_have_attribute("data-state", "ready")
    page.locator(".outline__details").click()
    page.locator(".panel textarea").fill(words["goal"])
    page.locator(".panel input[type=number]").last.fill("101")
    expect(page.locator("#details-wrong")).not_to_be_empty()
    scan(page, "details with an error")
    page.locator(".panel input[type=number]").last.fill("70")
    author.saved()
    expect(page.locator("#details-wrong")).to_be_empty()
    lesson = page.locator(".lesson a").get_attribute("href")
    course = page.url.split("#")[0]

    def look(name, address, extra=None):
        page.goto("about:blank")
        page.goto(address)
        page.locator(".lesson a, .learner h1, .ledger li").first.wait_for(state="attached")
        if extra:
            extra()
        scan(page, f"{language} {name}")
        for size, (width, height) in SIZES.items():
            page.set_viewport_size({"width": width, "height": height})
            no_sideways_scroll(page, f"{language} {name} {size}")
            shot(page, f"{language}-{name}-{size}")
            if size == "mobile":
                scan(page, f"{language} {name} {size}")
        page.set_viewport_size(dict(zip(("width", "height"), SIZES["desktop"], strict=True)))

    look("list", f"{server}/studio/")
    look("editor", course + lesson)
    look("outline", course + "#outline")
    look("details", course + "#details")
    look("publish", course + "#publish")
    look("cover", course + "preview/")
    look("learn", course + "preview/" + lesson.split("/")[1] + "/")

    # The learner's activities work in the preview
    question = page.locator("[data-activity=question]")
    question.locator("input").first.check()
    question.locator("button").click()
    expect(question.locator(".result")).to_have_attribute("data-passed", "false")
    question.locator("button").click()
    question.locator("input").nth(1).check()
    question.locator("button").click()
    expect(question.locator(".result")).to_have_attribute("data-passed", "true")
    page.locator("[data-activity=checklist] input").first.check()
    expect(page.locator("[data-activity=checklist] [role=status]")).to_contain_text("1")
    page.locator("[data-activity=acknowledgment] button").click()
    expect(page.locator("[data-activity=acknowledgment] .result")).not_to_be_empty()
    scan(page, "answered activities")
    page.locator("#width input").last.check()
    shot(page, f"{language}-learn-answered-phone-width")
    author.done()
