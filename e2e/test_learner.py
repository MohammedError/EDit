"""An employee takes a course in a real browser: opened from the Studio, found on their page, done, left, resumed,
updated to a new version, passed. Uses the Studio suite's own server, so Docker is not needed.

    .venv\\Scripts\\python -m pytest -c e2e/pytest.ini e2e/test_learner.py

Everyone and everything here is made up for the test.
"""

import hashlib
import re
import secrets

import pytest
from conftest import shot
from playwright.sync_api import expect
from test_studio import SIZES, Author, manage_shell, no_sideways_scroll, scan, server  # noqa: F401

COURSE = """
import datetime
from django.contrib.auth.models import Group
from django.utils import timezone
from apps.accounts.models import LoginToken, User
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
           "again": "حاول مرة أخرى", "passed": "اجتزت الدورة", "module": "وحدة تجريبية"},
    "en": {"course": "Placeholder course for employees", "goal": "A placeholder goal in one line.", "lessons": ["Lesson one", "Lesson two", "Lesson three"],
           "text": "A short placeholder paragraph for the reading page.", "q": "A placeholder question", "options": ["First answer", "Second answer"],
           "why": "A placeholder explanation", "item": "Placeholder item", "say": "I confirm this is placeholder text", "start": "Start the course",
           "next": "Next lesson", "summary": "Course summary", "again": "Try again", "passed": "You have passed the course", "module": "Placeholder module"},
}


def build_course(server, language, title):  # noqa: F811
    w = WORDS[language]
    return manage_shell(server, COURSE + f"""
w = {w!r}
course = services.create_course(author, {title!r}, {language!r})
def do(op, **payload): return services.apply(author, course.pk, op, payload)
def add(lesson, kind, data):
    pk = do("block.add", lesson=lesson, kind=kind)["focus"]["id"]; do("block.update", id=pk, revision=0, data=data)
do("course.update", revision=0, data={{"title": {title!r}, "goal": w["goal"], "language": {language!r}, "minutes": 10, "pass_mark": 50}})
lessons = [do("lesson.add", title=x)["focus"]["id"] for x in w["lessons"]]
for x in lessons: add(x, "text", {{"html": "<p>" + w["text"] + "</p>"}})
add(lessons[1], "question", {{"prompt": w["q"], "attempts": 3, "explanation": w["why"], "options": [{{"key": "a", "text": w["options"][0]}}, {{"key": "b", "text": w["options"][1], "correct": True}}]}})
add(lessons[2], "checklist", {{"prompt": "", "items": [{{"key": "one", "text": w["item"] + " 1"}}, {{"key": "two", "text": w["item"] + " 2"}}]}})
add(lessons[2], "acknowledgment", {{"statement": w["say"]}})
course.refresh_from_db(); services.publish(author, course.pk, course.revision)
print("E2E:" + str(course.pk))
""")


class Learner(Author):
    """Comes in through the real one-time link page, with a token made for the test."""

    def sign_in(self):
        token = secrets.token_urlsafe(24)
        manage_shell(self.server, COURSE + f"""
email = {self.name + "@example.test"!r}
user, _ = User.objects.get_or_create(email=email, defaults={{"full_name": "Test Learner", "preferred_language": {self.language!r}}})
Employee.objects.get_or_create(email=email, defaults={{"full_name": "Test Learner", "user": user, "preferred_language": {self.language!r}}})
LoginToken.objects.create(user=user, token_hash={hashlib.sha256(token.encode()).hexdigest()!r}, expires_at=timezone.now() + datetime.timedelta(minutes=5))
""")
        self.page.goto(f"{self.server}/sign-in/link/{token}/")
        return self

    def enter(self):
        self.page.locator("main .button").click()
        expect(self.page).to_have_url(re.compile(r"/learn/$"))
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

    look("link")
    learner.enter()
    expect(page.locator("h3", has_text=title)).to_have_count(0)  # published is not open
    look("home-before")

    # Publishing assigned it to nobody. Whoever runs training assigns it, after seeing who it reaches.
    trainer = Author(browser, server, "trainer", language).sign_in()
    desk = trainer.page
    desk.goto(f"{server}/manage/training/assign/{course}/")
    expect(desk.locator("#assign-go")).to_be_disabled()  # nobody chosen yet
    scan(desk, f"{language} assign with nobody chosen")
    desk.locator(".option-card", has_text=("جميع الموظفين" if language == "ar" else "Everyone")).click()
    expect(desk.locator("#assign-go")).to_be_enabled()
    expect(desk.locator(".result__total strong")).not_to_have_text("0")
    desk.locator("#due").fill("2035-05-20")
    scan(desk, f"{language} assign")
    shot(desk, f"learn-{language}-assign")
    desk.locator("#assign-go").click()
    expect(desk).to_have_url(re.compile(r"/manage/training/assignments/\d+/$"))
    scan(desk, f"{language} assignment record")
    shot(desk, f"learn-{language}-assignment")
    trainer.done()

    # The employee finds it and starts
    page.reload()
    look("home-new")
    page.locator(".focus h2 a, .home h3 a", has_text=title).first.click()  # nothing begun: it is the one to start
    look("cover")
    page.locator(".cover .button").click()
    expect(page.locator("h1")).to_have_text(w["lessons"][0])
    page.locator(".onward .button").click()
    question = page.locator("[data-activity=question]")
    question.locator("input").first.check()
    question.locator("button").click()
    expect(question.locator(".result")).to_have_attribute("data-passed", "false")
    look("wrong-answer")

    # Leaves in the middle, comes back to the same place and the same answer
    page.goto(f"{server}/learn/")
    expect(page.locator(".focus")).to_contain_text(w["lessons"][2])  # answering is enough to go on; passing is separate
    look("home-started")
    page.locator(".focus h2 a").click()
    expect(page.locator(".cover__go")).to_contain_text(w["lessons"][2])
    look("cover-started")
    page.locator(".contents a", has_text=w["lessons"][1]).click()
    expect(question.locator(".result")).to_have_attribute("data-passed", "false")
    expect(question.locator("input").first).to_be_checked()
    question.locator("button").click()
    question.locator("input").nth(1).check()
    question.locator("button").click()
    expect(question.locator(".result")).to_have_attribute("data-passed", "true")
    page.reload()
    expect(question.locator(".result")).to_have_attribute("data-passed", "true")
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
    expect(work.locator(".panel section").last).to_contain_text(re.compile("1"))
    shot(work, f"learn-{language}-opening-results")
    learner.done()
    studio.done()


def test_a_new_version_reaches_learners_only_when_the_author_moves_them(browser, server):  # noqa: F811
    title = f"Version course {secrets.token_hex(2)}"
    course = build_course(server, "en", title)
    manage_shell(server, COURSE + f'assign_all({course!r})')
    learner = Learner(browser, server, "learner-versions", "en").sign_in().enter()
    page = learner.page
    page.locator(".focus h2 a, .home h3 a", has_text=title).first.click()  # nothing begun: it is the one to start
    page.locator(".cover .button").click()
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
course.refresh_from_db(); services.publish(author, course.pk, course.revision)
""")
    page.goto(first)
    expect(page.locator(".prose")).not_to_contain_text("Corrected")

    trainer = Author(browser, server, "trainer", "en").sign_in()
    work = trainer.page
    work.on("dialog", lambda dialog: dialog.accept())  # moving people is confirmed first
    work.goto(f"{server}/manage/training/")
    work.locator(".ledger-list a", has_text=title).first.click()
    shot(work, "learn-move")
    work.get_by_role("button", name="Move people who have not finished to version 2").click()
    expect(work.get_by_role("button", name="Move people who have not finished to version 2")).to_have_count(0)
    page.goto(f"{server}/learn/{course}/")
    expect(page.locator(".cover__note")).to_be_visible()
    scan(page, "updated cover")
    shot(page, "learn-updated-cover")
    page.locator(".cover .button").click()
    expect(page.locator(".prose")).to_contain_text("Corrected")
    page.locator(".onward .button").click()  # the answer on the unchanged question is still there
    expect(page.locator("[data-activity=question] .result")).to_have_attribute("data-passed", "true")
    learner.done()
    trainer.done()


def test_the_sign_in_pages(browser, server):  # noqa: F811
    for language in ("ar", "en"):
        visitor = Author(browser, server, "nobody", language)
        page = visitor.page
        page.goto(f"{server}/learn/")
        expect(page.locator("#id_username")).to_be_visible()  # signed out: the sign in page, which offers the link too
        scan(page, f"{language} password sign-in")
        page.goto(f"{server}/sign-in/")
        expect(page.locator("#id_email")).to_be_visible()
        scan(page, f"{language} link sign-in")
        shot(page, f"learn-{language}-signin")
        page.locator("#id_email").fill("not an address")
        page.locator("main form .button").click()
        expect(page.locator("#email-error")).to_be_visible()
        scan(page, f"{language} link sign-in error")
        page.goto(f"{server}/sign-in/sent/")
        scan(page, f"{language} link sent")
        page.goto(f"{server}/sign-in/link/not-a-token/")
        scan(page, f"{language} dead link")
        page.set_viewport_size({"width": 390, "height": 844})
        no_sideways_scroll(page, "dead link")
        visitor.done()
