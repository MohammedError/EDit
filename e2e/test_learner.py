"""An employee takes a course in a real browser: opened from the Studio, found on their page, done, left, resumed,
updated to a new version, passed. Uses the Studio suite's own server, so Docker is not needed.

    .venv\\Scripts\\python -m pytest -c e2e/pytest.ini e2e/test_learner.py

Everyone and everything here is made up for the test.
"""

import re
import secrets

import pytest
from conftest import shot
from playwright.sync_api import expect
from test_studio import PASSWORD, SIZES, Author, manage_shell, no_sideways_scroll, scan, server  # noqa: F401

COURSE = """
import datetime
from django.contrib.auth.models import Group
from django.utils import timezone
from apps.accounts.models import User
from apps.courses import learning, services
from apps.courses.models import Block
from apps.people.models import Department, Employee
author = User.objects.get(email="gallery@example.test")
Department.objects.get_or_create(name="Placeholder department")
def assign_all(course_id):
    # Everyone, as a training manager would assign it; people who sign in later join it on their own date.
    from apps.courses.models import Assignment, CourseVersion
    Assignment.objects.create(course_id=course_id, version=CourseVersion.objects.filter(course_id=course_id).first(), required=False,
                              rule={"everyone": True}, language_policy="fallback", created_by=author)
"""

WORDS = {
    "ar": {"course": "دورة تجريبية للموظف", "goal": "هدف تجريبي من سطر واحد.", "lessons": ["الدرس الأول", "الدرس الثاني", "الدرس الثالث"],
           "text": "فقرة تجريبية قصيرة لصفحة القراءة.", "q": "سؤال تجريبي", "options": ["إجابة أولى", "إجابة ثانية"], "why": "تفسير تجريبي",
           "item": "بند تجريبي", "say": "أقر بأن هذا نص تجريبي", "start": "ابدأ الدورة", "next": "الدرس التالي", "summary": "ملخص الدورة",
           "again": "حاول مرة أخرى", "passed": "اجتزت الدورة", "module": "وحدة تجريبية",
           "situation": "موقف تجريبي فيه كلمات تحسم الإجابة", "cue": "كلمات تحسم الإجابة"},
    "en": {"course": "Placeholder course for employees", "goal": "A placeholder goal in one line.", "lessons": ["Lesson one", "Lesson two", "Lesson three"],
           "text": "A short placeholder paragraph for the reading page.", "q": "A placeholder question", "options": ["First answer", "Second answer"],
           "why": "A placeholder explanation", "item": "Placeholder item", "say": "I confirm this is placeholder text", "start": "Start the course",
           "next": "Next lesson", "summary": "Course summary", "again": "Try again", "passed": "You have passed the course", "module": "Placeholder module",
           "situation": "A placeholder situation with the words that decide it", "cue": "the words that decide it"},
}


def build_course(server, language, title):  # noqa: F811
    w = WORDS[language]
    return manage_shell(server, COURSE + f"""
w = {w!r}
course = services.create_course(author, {title!r}, {language!r})
def do(op, **payload): return services.apply(author, course.pk, op, payload)
def add(lesson, kind, data):
    pk = do("block.add", lesson=lesson, kind=kind)["focus"]["id"]; do("block.update", id=pk, revision=0, data=data)
do("course.update", revision=0, data={{"title": {title!r}, "goal": w["goal"], "language": {language!r}, "minutes": 10, "scored": True, "pass_mark": 50}})
lessons = [do("lesson.add", title=x)["focus"]["id"] for x in w["lessons"]]
for x in lessons: add(x, "text", {{"html": "<p>" + w["text"] + "</p>"}})
source = {{"items": [{{"key": "s", "title": w["text"], "publisher": w["module"], "url": "https://example.test/source", "date": "2026"}}]}}
for x in lessons: add(x, "sources", source)  # every lesson names where its facts come from
add(lessons[1], "question", {{"prompt": w["q"], "attempts": 3, "explanation": w["why"], "situation": w["situation"], "cue": w["cue"],
                             "options": [{{"key": "a", "text": w["options"][0]}}, {{"key": "b", "text": w["options"][1], "correct": True}}]}})
add(lessons[2], "checklist", {{"prompt": "", "items": [{{"key": "one", "text": w["item"] + " 1"}}, {{"key": "two", "text": w["item"] + " 2"}}]}})
add(lessons[2], "acknowledgment", {{"statement": w["say"]}})
services.apply(author, course.pk, "review.confirm", {{"keys": list(services.REVIEW_CHECKS)}})  # the six checks, as the owner confirms them
course.refresh_from_db(); services.publish(author, course.pk, course.revision)
print("E2E:" + str(course.pk))
""")


class Learner(Author):
    """An employee with an active account, signing in on the real page with their password."""

    def sign_in(self):
        manage_shell(self.server, COURSE + f"""
import os
email = {self.name + "@example.test"!r}
user, _ = User.objects.get_or_create(email=email, defaults={{"full_name": "Test Learner", "preferred_language": {self.language!r}}})
user.set_password(os.environ["STUDIO_E2E_PASSWORD"]); user.save()
Employee.objects.get_or_create(email=email, defaults={{"full_name": "Test Learner", "user": user, "preferred_language": {self.language!r},
                                                      "source": Employee.Source.ACADEMY, "account_status": Employee.AccountStatus.ACTIVE}})
""")
        self.page.goto(f"{self.server}/accounts/login/")
        self.page.locator("#id_username").fill(f"{self.name}@example.test")
        self.page.locator("#id_password").fill(PASSWORD)
        self.page.locator("main form .button").click()
        expect(self.page).to_have_url(re.compile(r"/learn/$"))
        return self

    def enter(self):  # signing in lands on their courses
        return self


@pytest.mark.parametrize("language", ["ar", "en"])
def test_from_opening_to_passing(browser, server, language):  # noqa: F811
    w = WORDS[language]
    title = f"{w['course']} {secrets.token_hex(2)}"
    course = build_course(server, language, title)
    studio = Author(browser, server, "gallery", language).sign_in()
    learner = Learner(browser, server, f"learner-{language}", language).sign_in()
    page = learner.page

    def look(name):
        scan(page, f"{language} {name}")
        for size, (width, height) in SIZES.items():
            page.set_viewport_size({"width": width, "height": height})
            no_sideways_scroll(page, f"{language} {name} {size}")
            shot(page, f"learn-{language}-{name}-{size}")
            if size == "mobile":
                scan(page, f"{language} {name} {size}")
        page.set_viewport_size({"width": 1440, "height": 900})

    expect(page.locator("h3", has_text=title)).to_have_count(0)  # published is not open
    look("home-before")

    # Publishing assigned it to nobody. Whoever runs training assigns it, after seeing who it reaches.
    trainer = Author(browser, server, "trainer", language).sign_in()
    desk = trainer.page
    desk.goto(f"{server}/studio/courses/{course}/#share")  # the availability step of the published course
    expect(desk.locator(".share__row")).to_have_count(0)  # nobody yet
    scan(desk, f"{language} availability with nobody")
    desk.locator(".share__extras summary").click()  # the due date and the note are folded until wanted
    desk.locator(".share input[name=due]").fill("2035-05-20")  # every employee and required are the defaults
    scan(desk, f"{language} availability")
    shot(desk, f"learn-{language}-assign")
    desk.locator(".share form .button--big").click()
    expect(desk.locator(".share__row")).to_have_count(1)
    expect(desk.locator(".share__row")).to_contain_text("2035-05-20")
    scan(desk, f"{language} made available")
    shot(desk, f"learn-{language}-assignment")
    trainer.done()

    # The employee finds it and starts
    page.reload()
    look("home-new")
    page.locator(".next h2 a, .desk h3 a", has_text=title).first.click()  # nothing begun: it is the one to start
    look("cover")
    page.locator(".dossier__go .button").click()
    expect(page.locator("h1")).to_have_text(w["lessons"][0])
    page.locator(".onward .button").click()
    question = page.locator("[data-activity=question]")
    question.locator("input").first.check()
    question.locator("button").click()
    expect(question.locator(".result")).to_have_attribute("data-passed", "false")
    expect(question.locator("mark.cue")).to_have_count(0)  # a scored question still open keeps its painted cue back
    look("wrong-answer")

    # Leaves in the middle, comes back to the same place and the same answer
    page.goto(f"{server}/learn/")
    expect(page.locator(".next")).to_contain_text(w["lessons"][2])  # answering is enough to go on; passing is separate
    look("home-started")
    page.locator(".next h2 a").click()
    expect(page.locator(".dossier__go")).to_contain_text(w["lessons"][2])
    look("cover-started")
    page.locator(".contents a", has_text=w["lessons"][1]).click()
    expect(question.locator(".result")).to_have_attribute("data-passed", "false")
    expect(question.locator("input").first).to_be_checked()
    question.locator("button").click()
    question.locator("input").nth(1).check()
    question.locator("button").click()
    expect(question.locator(".result")).to_have_attribute("data-passed", "true")
    expect(question.locator("mark.cue")).to_have_text(w["cue"])  # settled: the deciding words are painted in the situation
    page.reload()
    expect(question.locator(".result")).to_have_attribute("data-passed", "true")
    expect(question.locator("mark.cue[data-still]")).to_have_text(w["cue"])  # and still painted, without motion, later
    expect(question.locator("button")).to_be_hidden()

    # The last lesson: a tick that cannot be saved is not shown as saved
    page.locator(".onward .button").click()
    boxes = page.locator("[data-activity=checklist] input")
    learner.context.set_offline(True)
    boxes.first.click()
    expect(page.locator("[data-activity=checklist] [role=alert]")).not_to_be_empty()
    expect(boxes.first).not_to_be_checked()
    learner.context.set_offline(False)
    with page.expect_response("**/answer/"):
        boxes.first.check()
    page.locator(".onward .button").click()
    expect(page.locator(".left li")).to_have_count(2)  # the other tick and the statement
    look("left")
    page.locator(".left a").first.click()
    expect(boxes.first).to_be_checked()
    with page.expect_response("**/answer/"):
        boxes.nth(1).check()
    page.locator("[data-activity=acknowledgment] button").click()
    expect(page.locator("[data-activity=acknowledgment] .result")).not_to_be_empty()
    look("last-lesson")
    page.locator(".onward .button").click()
    expect(page.locator("h1")).to_have_text(w["passed"])
    expect(page.locator(".finale")).to_contain_text("100 بالمئة" if language == "ar" else "100 percent")
    look("passed")
    page.goto(f"{server}/learn/")
    expect(page.locator(".is-passed")).to_have_count(1)
    look("home-done")

    # The author sees how it went, in numbers only
    work = studio.page
    work.goto(f"{server}/studio/courses/{course}/#publish")
    expect(work.locator(".panel section").last).to_contain_text("بدأها 1 وأكملها 1 واجتازها 1" if language == "ar" else "Started 1 completed 1 passed 1")
    expect(work.locator(".panel section").last).not_to_contain_text("Test Learner")  # counts, never names
    shot(work, f"learn-{language}-opening-results")
    learner.done()
    studio.done()


def test_a_new_version_reaches_learners_only_when_the_author_moves_them(browser, server):  # noqa: F811
    title = f"Version course {secrets.token_hex(2)}"
    course = build_course(server, "en", title)
    manage_shell(server, COURSE + f'assign_all({course!r})')
    learner = Learner(browser, server, "learner-versions", "en").sign_in().enter()
    page = learner.page
    page.locator(".next h2 a, .desk h3 a", has_text=title).first.click()  # nothing begun: it is the one to start
    page.locator(".dossier__go .button").click()
    first = page.url
    page.locator(".onward .button").click()
    page.locator("[data-activity=question] input").nth(1).check()
    page.locator("[data-activity=question] button").click()
    expect(page.locator("[data-activity=question] .result")).to_have_attribute("data-passed", "true")

    manage_shell(server, COURSE + f"""
from apps.courses.models import Course
course = Course.objects.get(pk={course!r})
text = Block.objects.filter(lesson__module__course=course, kind="text").order_by("lesson__position").first()
services.apply(author, course.pk, "block.update", {{"id": str(text.pk), "revision": text.revision, "data": {{"html": "<p>Corrected</p>"}}}})
services.apply(author, course.pk, "review.confirm", {{"keys": list(services.REVIEW_CHECKS)}})
course.refresh_from_db(); services.publish(author, course.pk, course.revision)
""")
    page.goto(first)
    expect(page.locator(".prose")).not_to_contain_text("Corrected")

    trainer = Author(browser, server, "trainer", "en").sign_in()
    work = trainer.page
    work.on("dialog", lambda dialog: dialog.accept())  # moving people is confirmed first
    work.goto(f"{server}/studio/courses/{course}/#share")
    expect(work.locator(".share__row", has_text="still on an earlier version")).to_contain_text("1")
    shot(work, "learn-move")
    work.get_by_role("button", name="Move them to version 2").click()  # after a confirmation that says what it does
    expect(work.get_by_role("button", name="Move them to version 2")).to_have_count(0)
    page.goto(f"{server}/learn/{course}/")
    expect(page.locator(".dossier__note")).to_be_visible()
    scan(page, "updated cover")
    shot(page, "learn-updated-cover")
    page.locator(".dossier__go .button").click()
    expect(page.locator(".prose")).to_contain_text("Corrected")
    page.locator(".onward .button").click()  # the answer on the unchanged question is still there
    expect(page.locator("[data-activity=question] .result")).to_have_attribute("data-passed", "true")
    learner.done()
    trainer.done()


def test_the_sign_in_pages(browser, server):  # noqa: F811
    """Every page someone sees before they are in: sign in, create an account, activate it with the emailed code, and
    choose a new password with one; each scanned, in both languages, without sideways scrolling on a phone."""
    for language in ("ar", "en"):
        visitor = Author(browser, server, "nobody", language)
        page = visitor.page
        page.goto(f"{server}/learn/")
        expect(page.locator("#id_username")).to_be_visible()  # signed out: the sign in page
        scan(page, f"{language} sign in")
        page.goto(f"{server}/sign-up/")
        expect(page.locator("#id_email")).to_be_visible()
        scan(page, f"{language} sign up")
        shot(page, f"learn-{language}-signup")
        page.locator("#id_full_name").fill("Test Visitor")
        page.locator("#id_email").fill("visitor@example.test")
        page.locator("#id_password").fill("short")  # the rules it misses are named at once, before anything is sent
        page.locator("main form .button").click()
        expect(page.locator("#id_password")).to_have_attribute("aria-invalid", "true")
        expect(page.locator(".rules [data-miss]").first).to_be_visible()
        expect(page).to_have_url(re.compile(r"/sign-up/$"))
        scan(page, f"{language} sign up with an error")
        for path, field in (("/sign-up/sent/", "#id_code"), ("/password/", "#id_email"), ("/password/sent/", "#id_code")):
            page.goto(f"{server}{path}")
            expect(page.locator(field)).to_be_visible()
            scan(page, f"{language} {path}")
        page.set_viewport_size({"width": 390, "height": 844})
        for path in ("/accounts/login/", "/sign-up/", "/sign-up/sent/", "/password/", "/password/sent/"):
            page.goto(f"{server}{path}")
            no_sideways_scroll(page, f"{language} {path} on a phone")
        visitor.done()


def test_the_page_turns_between_lessons_only_where_motion_is_welcome(browser, server):  # noqa: F811
    """The cross-document view transition between lessons (docs/academy/visual/validation.md): with motion welcome the
    next lesson is revealed through a transition; with less motion it is simply there."""
    title = f"Turn course {secrets.token_hex(2)}"
    course = build_course(server, "en", title)
    manage_shell(server, COURSE + f'assign_all({course!r})')
    learner = Learner(browser, server, "learner-turn", "en").sign_in()
    page = learner.page
    learner.context.add_init_script(
        "window.addEventListener('pagereveal', (e) => sessionStorage.setItem('turned', String(Boolean(e.viewTransition))));")
    for motion, turned in (("no-preference", "true"), ("reduce", "false")):
        page.emulate_media(reduced_motion=motion)
        page.goto(f"{server}/learn/{course}/")
        page.locator(".contents a", has_text=WORDS["en"]["lessons"][0]).first.click()  # always from the first lesson
        expect(page.locator("h1")).to_have_text(WORDS["en"]["lessons"][0])
        page.evaluate("sessionStorage.removeItem('turned')")
        page.locator(".onward .button").click()
        expect(page.locator("h1")).to_have_text(WORDS["en"]["lessons"][1])
        assert page.evaluate("sessionStorage.getItem('turned')") == turned, motion
    learner.done()


SYNTHETIC_PORTRAITS = """
import io
from PIL import Image
from django.utils import timezone
from apps.people import portraits
from apps.people.models import Employee, Portrait

def synthetic(i):
    # A plain coloured gradient, never a face: real portraits come only from the owner with each employee's consent.
    base = Image.linear_gradient("L").resize((900, 1200)).convert("RGB")
    out = io.BytesIO()
    Image.blend(base, Image.new("RGB", (900, 1200), (60 + 30 * i, 120, 200 - 20 * i)), 0.5).save(out, "JPEG", quality=90)
    return out.getvalue()
"""


def test_the_people_of_eves_arts_and_the_welcome_draw_only_approved_pictures(browser, server):  # noqa: F811
    """decisions.md D5 in a real browser: three approved public and three approved academy portraits (synthetic
    gradients) appear as faces only, no names and no words, on the learner's home in both languages and on a phone; the
    welcome shows only the public three to a visitor. Every picture arrives and both pages pass the accessibility scan."""
    manage_shell(server, SYNTHETIC_PORTRAITS + """
for i in range(6):
    employee, _ = Employee.objects.get_or_create(email=f"synthetic.portrait.{i}@example.test", defaults={
        "full_name": f"Synthetic Portrait {i}", "source": Employee.Source.ACADEMY, "account_status": Employee.AccountStatus.ACTIVE})
    portrait, _ = portraits.store(employee, synthetic(i), f"{i}.jpg", "public" if i < 3 else "academy", "synthetic test picture")
    Portrait.objects.filter(pk=portrait.pk).update(approved_at=timezone.now())
""")
    arrived = """(selector) => [...document.querySelectorAll(selector)].map((i) => i.complete && i.naturalWidth > 0 && i.alt === '')"""
    try:
        for language, size in (("ar", "desktop"), ("en", "mobile")):
            learner = Learner(browser, server, f"learner-people-{language}", language, size).sign_in()
            page = learner.page
            band = page.locator("section.people")
            faces = band.locator(".people__faces img")
            expect(faces).to_have_count(6)
            faces.last.scroll_into_view_if_needed()
            page.wait_for_function("(s) => [...document.querySelectorAll(s)].every((i) => i.complete)", arg=".people__faces img")
            assert page.evaluate(arrived, ".people__faces img") == [True] * 6, language
            words = [line for line in band.inner_text().splitlines() if line.strip()]
            assert len(words) == 2 and "Synthetic" not in band.inner_text(), words  # the title and the note, nothing else
            scan(page, f"the people of EVES ARTS {language} {size}")
            no_sideways_scroll(page, f"the people of EVES ARTS {language} {size}")
            learner.done()
        visitor = browser.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        page = visitor.new_page()
        page.goto(f"{server}/")
        tiles = page.locator(".welcome-arch__tile--person img")
        expect(tiles).to_have_count(3)  # only the public three, never the academy ones
        page.wait_for_function("(s) => [...document.querySelectorAll(s)].every((i) => i.complete)", arg=".welcome-arch__tile--person img")
        assert page.evaluate(arrived, ".welcome-arch__tile--person img") == [True] * 3
        assert "Synthetic" not in page.locator("main").inner_text()
        scan(page, "the welcome with portraits")
        visitor.close()
    finally:
        manage_shell(server, """
from apps.people.models import Employee
Employee.objects.filter(email__startswith="synthetic.portrait.").delete()  # their portraits go with them
""")
