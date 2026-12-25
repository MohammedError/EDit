"""Compatibility checks a desktop browser can make on this PC, beyond the journeys (docs/academy/execution-inventory.md,
"Validation"): the keyboard alone, a touch phone, reflow at 320 CSS pixels (WCAG 1.4.10, the same as 400 percent
zoom on a 1280 pixel screen), and Windows high contrast (forced colours).

They run in the installed browser E2E_CHANNEL names (Microsoft Edge by default, `chrome` for Google Chrome). A phone
here is emulated by that desktop browser (touch events, a coarse pointer, a small screen): it is not a real device, and
none of this replaces a real phone or a screen reader in a person's hands.
"""

import secrets

from playwright.sync_api import expect
from test_learner import COURSE, WORDS, Learner, build_course
from test_studio import Author, manage_shell, no_sideways_scroll, scan, server  # noqa: F401

FOCUS_SHOWN = """() => { const e = document.activeElement, s = getComputedStyle(e);
  return (s.outlineStyle !== 'none' && parseFloat(s.outlineWidth) > 0) || s.boxShadow !== 'none'; }"""


def course_for_everyone(server, language="en"):
    course = build_course(server, language, f"{WORDS[language]['course']} {secrets.token_hex(2)}")
    manage_shell(server, COURSE + f"assign_all({course!r})")
    return course


def tab_to(page, selector, label, limit=80):
    """Press Tab until the focus is on selector, as someone without a mouse would, and check it shows where it is."""
    for _ in range(limit):
        page.keyboard.press("Tab")
        if page.evaluate("(s) => document.activeElement && document.activeElement.matches(s)", selector):
            assert page.evaluate(FOCUS_SHOWN), f"{label}: the focus on {selector} cannot be seen"
            return
    raise AssertionError(f"{label}: Tab never reached {selector}")


class TouchLearner(Learner):
    """The same employee on a phone with a touch screen, as the desktop browser emulates one."""

    def __init__(self, browser, server, name, language):  # noqa: F811
        self.server, self.language, self.name = server, language, name
        self.context = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=3, is_mobile=True,
                                           has_touch=True, reduced_motion="reduce")
        self.context.add_cookies([{"name": "academy_language", "value": language, "url": server}])
        self.page = self.open()


def test_a_learner_answers_and_moves_on_with_the_keyboard_alone(browser, server):  # noqa: F811
    w = WORDS["en"]
    course = course_for_everyone(server)
    learner = Learner(browser, server, "learner-keys", "en").sign_in()
    page = learner.page
    page.goto(f"{server}/learn/{course}/")
    tab_to(page, ".course-head__go .button", "the course")
    page.keyboard.press("Enter")
    expect(page.locator("h1")).to_have_text(w["lessons"][0])
    tab_to(page, ".onward__next", "lesson one")
    page.keyboard.press("Enter")
    expect(page.locator("h1")).to_have_text(w["lessons"][1])
    question = page.locator("[data-activity=question]")
    tab_to(page, "[data-activity=question] input", "the question")
    page.keyboard.press("ArrowDown")  # within a group of choices the arrows choose, as in every form
    expect(question.locator("input").nth(1)).to_be_checked()
    tab_to(page, "[data-activity=question] button", "the question")
    page.keyboard.press("Enter")
    expect(question.locator(".result")).to_have_attribute("data-passed", "true")
    tab_to(page, ".onward__next", "lesson two")
    page.keyboard.press("Enter")
    expect(page.locator("h1")).to_have_text(w["lessons"][2])
    tab_to(page, "[data-activity=checklist] input", "the checklist")
    with page.expect_response("**/answer/"):
        page.keyboard.press("Space")
    expect(page.locator("[data-activity=checklist] input").first).to_be_checked()
    learner.done()


def test_a_touch_phone_takes_a_lesson_by_tapping(browser, server):  # noqa: F811
    w = WORDS["ar"]
    course = course_for_everyone(server, "ar")
    learner = TouchLearner(browser, server, "learner-touch", "ar").sign_in()
    page = learner.page
    assert page.evaluate("matchMedia('(pointer: coarse)').matches && navigator.maxTouchPoints > 0")  # the phone is in effect
    page.goto(f"{server}/learn/{course}/")
    page.locator(".course-head__go .button").tap()
    expect(page.locator("h1")).to_have_text(w["lessons"][0])
    page.locator(".onward .button").tap()
    question = page.locator("[data-activity=question]")
    question.locator(".choice").nth(1).tap()  # the whole row is the target, not only the small circle
    expect(question.locator("input").nth(1)).to_be_checked()
    question.locator("button").tap()
    expect(question.locator(".result")).to_have_attribute("data-passed", "true")
    expect(question.locator("mark.cue")).to_have_text(w["cue"])
    scan(page, "a touch phone, the settled question")
    no_sideways_scroll(page, "a touch phone, the settled question")
    learner.done()


def test_every_page_reflows_at_320_pixels(browser, server):  # noqa: F811
    """WCAG 1.4.10: nothing needs scrolling sideways at 320 CSS pixels, signed out, as a learner, and as an author."""
    w = WORDS["en"]
    course = course_for_everyone(server)
    for language in ("ar", "en"):
        visitor = browser.new_context(viewport={"width": 320, "height": 640}, reduced_motion="reduce")
        visitor.add_cookies([{"name": "academy_language", "value": language, "url": server}])
        page = visitor.new_page()
        for path in ("/", "/accounts/login/", "/sign-up/", "/password/"):
            page.goto(f"{server}{path}")
            no_sideways_scroll(page, f"320 {language} {path}")
        visitor.close()
    learner = Learner(browser, server, "learner-narrow", "en").sign_in()
    page = learner.page
    page.set_viewport_size({"width": 320, "height": 640})
    page.reload()
    no_sideways_scroll(page, "320 learner home")
    page.goto(f"{server}/learn/{course}/")
    no_sideways_scroll(page, "320 course")
    page.locator(".contents a", has_text=w["lessons"][1]).click()
    question = page.locator("[data-activity=question]")
    question.locator("input").nth(1).check()
    question.locator("button").click()
    expect(question.locator(".result")).to_have_attribute("data-passed", "true")
    no_sideways_scroll(page, "320 settled question")
    learner.done()
    for language in ("ar", "en"):
        author = Author(browser, server, "gallery", language).sign_in()
        author.page.set_viewport_size({"width": 320, "height": 640})
        for path in ("/studio/", "/studio/courses/", f"/studio/courses/{course}/#share"):
            author.page.goto(f"{server}{path}")
            author.page.wait_for_load_state("networkidle")
            no_sideways_scroll(author.page, f"320 {language} {path}")
        author.done()


def test_high_contrast_keeps_every_focus_and_control_visible(browser, server):  # noqa: F811
    """Windows high contrast replaces colours, backgrounds and shadows with the person's own: a focus or a control drawn
    only with a colour or a shadow disappears. Every control must keep an edge and every focus an outline."""
    course = course_for_everyone(server)
    learner = Learner(browser, server, "learner-contrast", "en").sign_in()
    page = learner.page
    page.emulate_media(forced_colors="active")
    assert page.evaluate("matchMedia('(forced-colors: active)').matches")
    edge = """() => [...document.querySelectorAll('main .button, main button, main input:not([type=hidden]), main select, main textarea')]
      .filter((e) => e.offsetParent !== null)
      .filter((e) => { const s = getComputedStyle(e); return !(parseFloat(s.borderTopWidth) > 0 && s.borderTopStyle !== 'none')
        && !['radio', 'checkbox'].includes(e.type); })
      .map((e) => e.outerHTML.slice(0, 90))"""
    for path in ("/learn/", f"/learn/{course}/"):
        page.goto(f"{server}{path}")
        assert page.evaluate(edge) == [], f"{path}: controls without an edge in high contrast"
        tab_to(page, "main a, main button", f"high contrast {path}")
    page.locator(".contents a", has_text=WORDS["en"]["lessons"][1]).click()
    assert page.evaluate(edge) == [], "the question: controls without an edge in high contrast"
    tab_to(page, "[data-activity=question] input", "high contrast question")
    learner.done()
    author = Author(browser, server, "gallery", "en").sign_in()
    page = author.page
    page.emulate_media(forced_colors="active")
    page.goto(f"{server}/studio/")
    page.locator("#new-title").focus()
    assert page.evaluate(FOCUS_SHOWN), "the new course field shows no focus in high contrast"
    author.create(f"Contrast course {secrets.token_hex(2)}")
    page.locator("#f1").focus()
    assert page.evaluate(FOCUS_SHOWN), "the course name field shows no focus in high contrast"
    author.done()


def test_the_page_turn_on_a_touch_phone(browser, server):  # noqa: F811
    """docs/academy/visual/validation.md asked for the lesson page turn to be seen again while a phone is emulated (an
    embedded browser had logged an aborted transition there): with motion welcome the next lesson is revealed through
    a transition, and the page reports no error."""
    w = WORDS["en"]
    course = course_for_everyone(server)
    learner = TouchLearner(browser, server, "learner-turn-phone", "en").sign_in()
    page = learner.page
    learner.context.add_init_script(
        "window.addEventListener('pagereveal', (e) => sessionStorage.setItem('turned', String(Boolean(e.viewTransition))));")
    page.emulate_media(reduced_motion="no-preference")
    page.goto(f"{server}/learn/{course}/")
    page.locator(".contents a", has_text=w["lessons"][0]).first.tap()
    expect(page.locator("h1")).to_have_text(w["lessons"][0])
    page.evaluate("sessionStorage.removeItem('turned')")
    page.locator(".onward__next").tap()
    expect(page.locator("h1")).to_have_text(w["lessons"][1])
    assert page.evaluate("sessionStorage.getItem('turned')") == "true"
    learner.done()  # fails on any console error, an aborted transition included
