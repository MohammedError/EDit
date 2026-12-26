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


_ENV = {}  # server address -> the environment its management commands need


def manage_shell(server, code):
    """Run Python in the test server's Django shell. Returns what it printed after E2E:, if anything.
    With -c, because `shell` does not read a script from stdin on Windows."""
    done = subprocess.run([sys.executable, "manage.py", "shell", "-c", code], text=True, encoding="utf-8", capture_output=True,
                          env=_ENV[server], cwd=ROOT, timeout=120)
    assert done.returncode == 0, done.stderr[-2000:]
    found = [line[4:] for line in done.stdout.splitlines() if line.startswith("E2E:")]
    return found[-1] if found else None


@pytest.fixture(scope="session")
def server(tmp_path_factory):
    folder = tmp_path_factory.mktemp("studio")
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        port = probe.getsockname()[1]
    env = {**os.environ, "DJANGO_DEBUG": "true", "DJANGO_SECRET_KEY": "e2e-local-only", "LOCAL_NO_REDIS": "true",
           "DATABASE_URL": f"sqlite:///{(folder / 'studio.sqlite3').as_posix()}", "EMAIL_TEST_MODE": "true",
           "EMAIL_TEST_BACKEND": "django.core.mail.backends.locmem.EmailBackend", "STUDIO_E2E_PASSWORD": PASSWORD, "PYTHONIOENCODING": "utf-8"}
    manage = [sys.executable, "manage.py"]
    subprocess.run([*manage, "migrate", "-v", "0"], env=env, cwd=ROOT, check=True, capture_output=True)
    subprocess.run([*manage, "shell", "-c", """
import os
from django.contrib.auth.models import Group
from apps.accounts.models import User
for name in ("milestone", "safety", "gallery"):
    user = User.objects.create_user(email=f"{name}@example.test", password=os.environ["STUDIO_E2E_PASSWORD"], full_name="Test Author")
    user.groups.add(Group.objects.get(name="course_author"))
trainer = User.objects.create_user(email="trainer@example.test", password=os.environ["STUDIO_E2E_PASSWORD"], full_name="Test Trainer")
trainer.groups.add(Group.objects.get(name="campaign_admin"))  # runs training: assigns courses (the full role is the Administrator alone)
"""], env=env, cwd=ROOT, check=True, capture_output=True)
    log = open(folder / "server.log", "w", encoding="utf-8")
    process = subprocess.Popen([*manage, "runserver", f"127.0.0.1:{port}", "--noreload"], env=env, cwd=ROOT, stdout=log, stderr=log)
    url = f"http://127.0.0.1:{port}"
    _ENV[url] = env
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
        expect(self.page.locator("#id_password")).to_have_count(0)  # a refused sign-in also stays at /studio/
        return self

    def create(self, title):
        self.page.locator("#new-title").fill(title)
        self.page.locator(".begin__go").click()
        # a new course opens at its first step, the course itself
        expect(self.page.locator("#journey [aria-current=step]")).to_have_attribute("href", "#about")
        return self

    def saved(self, page=None):
        expect((page or self.page).locator("#save")).to_have_attribute("data-state", "saved", timeout=10000)

    def step(self, name):
        self.page.locator(f'#journey a[href="#{name}"]').click()
        expect(self.page.locator("#journey [aria-current=step]")).to_have_attribute("href", f"#{name}")

    def first_lesson(self, title):
        self.step("content")
        self.page.locator(".start__box").fill(title)
        self.page.locator(".start__go .button").click()
        expect(self.page.locator(".title-input")).to_have_value(title)

    def add(self, kind_label):
        count = self.page.locator(".block").count()
        self.page.locator(".canvas > .palette").get_by_role("button", name=kind_label, exact=True).click()
        expect(self.page.locator(".block")).to_have_count(count + 1)
        return self.page.locator(".block").last

    def done(self):
        self.context.close()
        assert not self.errors, self.errors


COVERED = """(targets) => targets.map((t) => { const e = document.querySelector(t); if (!e) return t + ' gone';
  const b = e.getBoundingClientRect(); const x = b.left + b.width / 2, y = b.top + 2; const on = document.elementFromPoint(x, y);
  return t + ' at ' + Math.round(b.top) + ' covered by ' + (on ? on.tagName + '.' + on.className : 'nothing') + ' scrollY ' + Math.round(scrollY); })"""


FOCUS_HIDDEN = """() => { const e = document.activeElement; if (!e || e === document.body) return null;
  const b = e.getBoundingClientRect(); if (!b.width || b.bottom < 0 || b.top > innerHeight) return null;
  const on = document.elementFromPoint(b.left + b.width / 2, Math.max(0, b.top) + Math.min(b.height, 8) / 2);
  const label = e.closest('label');
  return on && (on === e || e.contains(on) || on.contains(e) || (label && on.closest('label') === label)) ? null : (on ? on.tagName + '.' + on.className : 'nothing'); }"""


def scan(page, label):
    # WCAG 2.4.11: whatever has focus is never hidden under the sticky header or rail. Then axe runs from the top of the
    # page, so a control that merely scrolled under a sticky header at that moment is not read as too small.
    hidden = page.evaluate(FOCUS_HIDDEN)
    assert hidden is None, f"{label}: the focused element is covered by {hidden}"
    page.evaluate("window.scrollTo(0, 0)")
    violations = Axe().run(page, options=AXE_TAGS).response["violations"]
    covered = [page.evaluate(COVERED, [n["target"][0] for n in v["nodes"]][:3]) for v in violations if v["id"] == "target-size"]
    assert not violations, f"{label}: {covered} " + "; ".join(
        f"{v['id']} ({v['impact']}) {v['help']}: {[(n['target'], n.get('failureSummary', '')[:300]) for n in v['nodes']][:3]}" for v in violations)


def no_sideways_scroll(page, label):
    wide = page.evaluate("""() => document.documentElement.scrollWidth <= window.innerWidth ? null
      : [...document.querySelectorAll('body *')].filter((e) => { const b = e.getBoundingClientRect(); return b.width && (b.right > innerWidth + 1 || b.left < -1) && !e.closest('.sr-only, .skip'); }).slice(0, 4).map((e) => e.outerHTML.slice(0, 90))""")
    assert wide is None, f"{label} scrolls sideways: {wide}"


# ---- The first milestone, through the five steps ------------------------------------------------------------------

def test_the_first_milestone(browser, server):
    author = Author(browser, server, "milestone").sign_in()
    page = author.page
    expect(page.locator(".begin")).to_be_visible()  # the first course has a page of its own
    page.locator(".begin__go").click()  # the title is required
    expect(page).to_have_url(re.compile(r"/studio/$"))
    author.create("دورة تجريبية")

    # Exactly five steps, always in view
    expect(page.locator("#journey li")).to_have_count(5)
    assert page.eval_on_selector_all("#journey a", "(links) => links.map((a) => a.getAttribute('href'))") == ["#about", "#content", "#assess", "#review", "#publish"]

    # 1 The course: its name and its goal are all it needs; a summary helps; the rest is optional and folded away
    expect(page.locator("#f1")).to_have_value("دورة تجريبية")
    expect(page.locator("#canvas :is(input, textarea, select):visible")).to_have_count(3)
    expect(page.locator("#about-more")).not_to_have_attribute("open", "")
    page.get_by_label("هدف الدورة").fill("هدف تجريبي")
    page.get_by_label("نبذة اختيارية عن الدورة").fill("نبذة تجريبية")
    author.saved()
    expect(page.locator('#journey [data-step="about"]')).to_have_attribute("data-state", "done")
    page.locator("#about-more summary").click()  # who it is for, when the author wants to say
    page.get_by_label("الفئة المستهدفة").fill("موظفون جدد")
    author.saved()
    page.locator("#onward .button").click()

    # 2 The lessons: the outline is typed as it comes to mind, and what it becomes is shown before anything is added
    expect(page.locator("#journey [aria-current=step]")).to_have_attribute("href", "#content")
    page.locator(".start__box").fill("الوحدة الأولى:\n  1. الدرس الأول\n  2. الدرس الثاني\nالوحدة الثانية:\n  - الدرس الثالث")
    expect(page.locator(".start__result")).to_have_text("وحدتان و3 دروس")
    page.locator(".start__go .button").click()

    # arranging them on a board is part of the same step, never a step of its own
    page.evaluate("location.hash = '#structure'")
    expect(page.locator("#journey [aria-current=step]")).to_have_attribute("href", "#content")
    expect(page.locator(".lesson")).to_have_count(3)
    expect(page.locator(".module__title")).to_have_count(2)
    page.locator(".lesson__title").nth(2).fill("الدرس الثالث المعدل")
    author.saved()

    # dragging a lesson within its module
    second, first = page.locator(".lesson").nth(1), page.locator(".lesson").nth(0)
    second.hover()
    start, target = second.locator(".handle").bounding_box(), first.bounding_box()
    page.mouse.move(start["x"] + 8, start["y"] + 12)
    page.mouse.down()
    page.mouse.move(target["x"] + 60, target["y"] + 20, steps=8)
    page.mouse.move(target["x"] + 60, target["y"] + 2, steps=3)
    page.mouse.up()
    expect(page.locator(".lesson__title").first).to_have_value("الدرس الثاني")
    author.saved()

    # Writing: the lessons stand beside the one being written and "next" walks through them
    page.locator("#onward .button").click()
    expect(page.locator("#journey [aria-current=step]")).to_have_attribute("href", "#content")
    page.locator("#outline a", has_text="الدرس الثاني").first.click()
    expect(page.locator(".title-input")).to_have_value("الدرس الثاني")
    text = author.add("نص")
    expect(text.locator(".rich__text")).to_be_focused()
    page.keyboard.type("نص تجريبي أول")
    author.add("خطوات")
    page.keyboard.type("خطوة")
    page.keyboard.press("Enter")
    page.keyboard.type("خطوة تالية")
    author.saved()
    page.keyboard.press("Alt+ArrowUp")
    expect(page.locator(".block").nth(0)).to_have_attribute("data-kind", "steps")
    expect(page.locator("#spoken")).to_contain_text("الموضع 1")
    shot(page, "milestone-editor")
    for title in ("الدرس الأول", "الدرس الثالث المعدل"):
        page.locator("#onward .button").click()
        expect(page.locator(".title-input")).to_have_value(title)
        author.add("نص")
        page.keyboard.type("محتوى")
        author.saved()
    expect(page.locator('#journey [data-step="content"]')).to_have_attribute("data-state", "done")

    # Ctrl+K finds a lesson by a few letters (inside the text Ctrl+K makes a link, so from outside it)
    page.locator(".stage-head h2").focus()
    page.keyboard.press("Control+k")
    page.keyboard.type("الثاني")
    page.keyboard.press("Enter")
    expect(page.locator(".title-input")).to_have_value("الدرس الثاني")

    # The preview beside the work, then over it
    page.locator("#look").click()
    expect(page.frame_locator("#live iframe").locator(".learner h1")).to_have_text("الدرس الثاني")
    page.locator('#live [data-size="full"]').click()
    page.keyboard.press("Escape")
    expect(page.locator("#live")).to_be_hidden()

    # Close the page, come back, find everything where it was
    address = page.url
    page.close()
    page = author.page = author.open()
    page.goto(f"{server}/studio/")
    expect(page.locator(".resume__list li")).to_have_count(1)
    # it resumes at the first step not done yet, never one already finished
    expect(page.locator(".resume__row")).to_have_attribute("href", re.compile(r"#(assess|review|publish)$"))
    expect(page.locator(".resume__next")).not_to_be_empty()
    shot(page, "milestone-list")
    page.goto(address.split("#")[0])
    expect(page.locator(".title-input")).to_have_value("الدرس الثاني")  # the last place, not the first step
    expect(page.locator(".block").nth(0).locator("textarea").nth(1)).to_have_value("خطوة تالية")

    # 3 Completion and passing: no questions here, so nothing to decide
    author.step("assess")
    expect(page.locator('#journey [data-step="assess"]')).to_have_attribute("data-state", "done")

    # 4 Review and preview: every lesson names where its facts come from, the course is seen as an employee will see
    # it at the widths employees use, then the six checks are confirmed
    author.step("review")
    for _ in range(3):
        page.locator("#canvas li.is-missing .button").first.click()
        source = page.locator('.block[data-kind="sources"]').last
        source.locator("input").nth(1).fill("مرجع تجريبي")  # its title; the publisher, link and date may follow
        author.saved()
        author.step("review")
    expect(page.locator("#canvas li.is-missing")).to_have_count(0)
    page.locator("#review-see .chip").nth(1).click()
    expect(page.locator("#review-see .device")).to_have_class(re.compile("device--desktop"))
    for check in page.locator('#canvas input[id^="check-"]').all():
        check.check()
    author.saved()

    # 5 Publish and share: nothing stands in the way any more, and publishing seals version 1
    author.step("publish")
    page.get_by_role("button", name="انشر الإصدار 1").click()
    expect(page.locator(".sealed")).to_be_visible()
    expect(page.locator(".versions li")).to_have_count(1)
    expect(page.locator('#journey [data-step="publish"]')).to_have_attribute("data-state", "done")
    shot(page, "milestone-published")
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
KINDS = {"ar": ["نص", "صورة", "ملف", "تنبيه", "خطوات", "تفاصيل", "موقف متفرع", "فاصل", "سؤال", "قائمة تحقق", "إقرار", "المصادر"],
         "en": ["Text", "Image", "File", "Notice", "Steps", "Details", "Branching scenario", "Divider", "Question", "Checklist",
                "Acknowledgment", "Sources"]}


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
    page.locator("#f1").wait_for()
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
        elif kind == "scenario":  # the words of every scene and choice, and what follows from each; a new one is linked already
            for area in block.locator("textarea").all():
                area.fill(words["short"])
            for choice in block.locator("input[type=text]").all():
                choice.fill(words["short"])
        elif kind == "sources":  # every lesson names where its facts come from (a lesson without one is not ready)
            fields = block.locator("input")  # publisher, title, link, date: what the review asks of a source
            fields.nth(0).fill(words["short"])
            fields.nth(1).fill(words["short"])
            block.locator("input[type=url]").fill("https://example.test/source")
            fields.nth(3).fill("2026")
        elif kind != "divider":
            for area in block.locator("textarea").all():
                area.fill(words["short"])
        author.saved()
    assert [t for t in page.locator(".block__issues").all_text_contents() if t] == []
    expect(page.locator(".lesson .mark")).to_have_attribute("data-state", "ready")
    author.step("about")
    page.get_by_label("هدف الدورة" if language == "ar" else "Course aim").fill(words["goal"])
    author.saved()
    page.evaluate("location.hash = '#assess'")  # a link straight to the assessment opens its step
    expect(page.locator("#journey [aria-current=step]")).to_have_attribute("href", "#assess")
    # Not every training is scored: the author says so before a pass mark is asked for.
    page.locator(".assess .purpose", has_text=("تحسب درجة" if language == "ar" else "Scored")).click()
    mark = page.get_by_label("درجة النجاح من 100" if language == "ar" else "Pass mark out of 100")
    expect(mark).to_have_value("75")  # the pass mark every Academy course uses, ready to change
    expect(page.locator("#assess-each")).not_to_have_attribute("open", "")  # each activity's points wait, folded
    mark.fill("101")
    expect(page.locator("#details-wrong")).not_to_be_empty()
    scan(page, "assessment with an error")
    mark.fill("70")
    author.saved()
    expect(page.locator("#details-wrong")).to_be_empty()
    lesson = "#" + page.locator(".ask a").first.get_attribute("href").split("#")[1].rsplit("/", 1)[0]
    course = page.url.split("#")[0]

    def look(name, address, extra=None):
        page.goto("about:blank")
        page.goto(address)
        page.locator(".lesson, .learner h1, .resume__list, .begin, #stage, .panel").first.wait_for(state="attached")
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
    look("about", course + "#about")
    look("structure", course + "#structure")
    look("review", course + "#review")
    look("content", course + lesson)
    look("assess", course + "#assess")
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
