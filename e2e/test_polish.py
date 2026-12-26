"""The final polish in a real browser: the theme switch changes the page in place and is kept, both themes pass axe on
the employee's main screens at desktop and phone widths, and the unveiling runs from the employee's own press, focuses
the wall label, is kept, and can be seen again. Uses the Studio suite's own server, so Docker is not needed."""

import secrets

import pytest
from conftest import shot
from playwright.sync_api import expect
from test_learner import COURSE, WORDS, Learner, build_course
from test_studio import manage_shell, no_sideways_scroll, scan, server  # noqa: F401

FINISH = """
from apps.courses import learning
from apps.courses.models import Assignment, Course, CourseVersion
from apps.people.models import Employee
course = Course.objects.get(pk={course!r})
version = CourseVersion.objects.filter(course=course).first()
Assignment.objects.get_or_create(course=course, version=version, defaults={{"required": False, "rule": {{"everyone": True}}, "language_policy": "fallback", "created_by": author}})
employee = Employee.objects.get(email={email!r})
learning.join_matching(employee)  # as when a person signs in after a course was assigned to everyone
for lesson in learning.lessons_of(version.snapshot):
    learning.open_lesson(employee, course.pk, lesson["id"])
    for block in lesson["blocks"]:
        if block["kind"] == "question": learning.respond(employee, course.pk, block["id"], ["b"])
        elif block["kind"] == "checklist": learning.respond(employee, course.pk, block["id"], [i["key"] for i in block["data"]["items"]])
        elif block["kind"] == "acknowledgment": learning.respond(employee, course.pk, block["id"], True)
print("E2E:" + str(learning.find(employee, course.pk)[1].passed_at is not None))
"""


def body_background(page):
    return page.evaluate("getComputedStyle(document.body).backgroundColor")


@pytest.mark.parametrize("language", ["ar", "en"])
def test_themes_and_the_unveiling(browser, server, language):  # noqa: F811
    title = f"{WORDS[language]['course']} {secrets.token_hex(2)}"
    course = build_course(server, language, title)
    learner = Learner(browser, server, f"polish-{language}", language).sign_in()
    page = learner.page

    # The switch in the account menu: the page turns dark at once, without a new page, and stays dark after a reload.
    page.locator(".app-bar__more > summary").click()
    menu = page.locator(".app-bar__menu form.theme")
    expect(menu.locator(".theme__save")).to_be_hidden()  # saved in the background, no button needed
    light = body_background(page)
    page.evaluate("window.__same = true")
    menu.locator("input[value=dark]").check()
    expect(page.locator("html")).to_have_attribute("data-theme", "dark")
    assert page.evaluate("window.__same") is True and body_background(page) != light
    page.wait_for_timeout(400)
    page.reload()
    expect(page.locator("html")).to_have_attribute("data-theme", "dark")
    scan(page, f"{language} home dark")

    # Finishing the course through the learning service itself, then the unveiling on the result page.
    assert manage_shell(server, COURSE + FINISH.format(course=course, email=f"polish-{language}@example.test")) == "True"
    page.goto(f"{server}/learn/{course}/summary/")
    stage = page.locator("[data-unveil]")
    expect(stage.locator(".unveil__veil")).to_be_visible()
    expect(page.locator(".finale h1")).to_be_visible()  # the result is never behind the veil
    scan(page, f"{language} veiled dark")
    shot(page, f"polish-{language}-veiled-dark")
    page.locator(".unveil__go").click()
    expect(page.locator(".unveil__veil")).to_have_count(0, timeout=6000)
    expect(page.locator(".label")).to_be_focused()
    expect(page.locator("#unveil-said")).not_to_be_empty()
    expect(page.locator(".label__by")).to_be_visible()
    scan(page, f"{language} unveiled dark")
    shot(page, f"polish-{language}-unveiled-dark")
    page.reload()
    expect(page.locator(".unveil__veil")).to_have_count(0)  # kept: the ceremony happens once
    again = page.locator(".unveil__again")
    expect(again).to_be_visible()
    again.click()
    expect(page.locator(".unveil__veil")).to_have_count(0, timeout=6000)
    expect(page.locator(".label")).to_be_focused()

    # Both themes on the phone: nothing scrolls sideways, axe passes.
    for theme in ("light", "dark"):
        page.evaluate(f"document.documentElement.dataset.theme = '{theme}'")
        for width in (320, 390):
            page.set_viewport_size({"width": width, "height": 800})
            for address in (f"/learn/{course}/summary/", "/learn/", "/account/"):
                page.goto(server + address)
                page.evaluate(f"document.documentElement.dataset.theme = '{theme}'")
                no_sideways_scroll(page, f"{language} {address} {theme} {width}")
                if width == 390:
                    scan(page, f"{language} {address} {theme} phone")
    page.set_viewport_size({"width": 1440, "height": 900})
    learner.done()


def test_the_unveiling_respects_less_motion(browser, server):  # noqa: F811
    course = build_course(server, "en", f"{WORDS['en']['course']} {secrets.token_hex(2)}")
    learner = Learner(browser, server, "polish-still", "en").sign_in()
    page = learner.page
    page.emulate_media(reduced_motion="reduce")
    assert manage_shell(server, COURSE + FINISH.format(course=course, email="polish-still@example.test")) == "True"
    page.goto(f"{server}/learn/{course}/summary/")
    page.locator(".unveil__go").click()
    expect(page.locator(".unveil__veil")).to_have_count(0, timeout=1500)  # the veil simply goes
    expect(page.locator(".label")).to_be_focused()
    learner.done()


@pytest.mark.parametrize("language", ["ar", "en"])
def test_a_dark_device_gets_dark_pages_that_pass_axe(browser, server, language):  # noqa: F811
    """No choice made: the device's dark setting alone (emulated) themes the sign in page, the certificate check and
    the Creation Center, and each passes axe."""
    from test_studio import Author

    context = browser.new_context(color_scheme="dark", reduced_motion="reduce", viewport={"width": 1440, "height": 900})
    context.add_cookies([{"name": "academy_language", "value": language, "url": server}])
    page = context.new_page()
    for address in ("/accounts/login/", "/check/"):
        page.goto(server + address)
        expect(page.locator("html")).to_have_attribute("data-theme", "system")
        assert page.evaluate("getComputedStyle(document.body).backgroundColor") == "rgb(12, 23, 36)"  # the dark wall
        scan(page, f"{language} {address} dark device")
    context.close()
    author = Author(browser, server, "gallery", language)  # an author the suite's server already has
    author.page.emulate_media(color_scheme="dark")
    author.sign_in()
    for address in ("/studio/", "/studio/courses/"):
        author.page.goto(server + address)
        assert author.page.evaluate("getComputedStyle(document.body).backgroundColor") == "rgb(12, 23, 36)"
        scan(author.page, f"{language} {address} dark device")
    author.done()
