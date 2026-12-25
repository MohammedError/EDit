"""Designed experiences (docs/academy/experience/system.md) in a real browser: an author builds a lesson's experience in
the Creation Center without code, previews it, publishes it, and an employee goes through it. The lesson has unfolding
details and three situations; the words are placeholders made up for the test. The lesson's own activities answer and
count as always: the parts only show the lesson differently."""

import os
import re
import secrets

import pytest
from playwright.sync_api import expect
from conftest import shot
from test_learner import COURSE, WORDS, Learner
from test_studio import Author, manage_shell, no_sideways_scroll, scan, server  # noqa: F401

from apps.courses.strings import strings

ITEMS = {"ar": ["بند أول تجريبي", "بند ثان تجريبي", "بند ثالث تجريبي"], "en": ["A first placeholder item", "A second placeholder item", "A third placeholder item"]}


def lesson_course(server, language, parts=True, languages=None):
    """A published course whose first lesson has details and three situations; with `parts`, its experience is already
    built and published (a path of decisions and the details explorer), as an author would in the Creation Center."""
    w = WORDS[language]
    title = f"{w['course']} {secrets.token_hex(2)}"
    found = manage_shell(server, COURSE + f"""
import json
w = {w!r}
items = {ITEMS[language]!r}
course = services.create_course(author, {title!r}, {language!r})
def do(op, **payload): return services.apply(author, course.pk, op, payload)
def add(lesson, kind, data):
    pk = do("block.add", lesson=lesson, kind=kind)["focus"]["id"]; do("block.update", id=pk, revision=0, data=data); return pk
do("course.update", revision=0, data={{"title": {title!r}, "goal": w["goal"], "language": {language!r}, "minutes": 10, "scored": False,
                                       "languages": {languages or [language]!r}}})
lesson = do("lesson.add", title=w["lessons"][0])["focus"]["id"]
add(lesson, "text", {{"html": "<p>" + w["text"] + "</p>"}})
d = add(lesson, "details", {{"items": [{{"title": t, "html": "<p>" + t + " " + w["text"] + "</p>"}} for t in items]}})
def ask(n):
    return {{"prompt": w["q"] + " " + str(n), "situation": w["situation"] + " " + str(n), "required": False, "options": [
        {{"key": "a", "text": w["options"][0] + " " + str(n), "feedback": w["why"] + " a" + str(n)}},
        {{"key": "b", "text": w["options"][1] + " " + str(n), "feedback": w["why"] + " b" + str(n)}},
        {{"key": "c", "text": w["item"] + " " + str(n), "feedback": w["why"] + " c" + str(n), "correct": True}}]}}
qs = [add(lesson, "question", ask(n)) for n in (1, 2, 3)]
add(lesson, "sources", {{"items": [{{"key": "s", "title": w["text"], "publisher": w["module"], "url": "https://example.test/source", "date": "2026"}}]}})
other = do("lesson.add", title=w["lessons"][1])["focus"]["id"]
add(other, "text", {{"html": "<p>" + w["text"] + "</p>"}})
add(other, "sources", {{"items": [{{"key": "s", "title": w["text"], "publisher": w["module"], "url": "https://example.test/source", "date": "2026"}}]}})
if {parts!r}:
    do("experience.save", lesson=lesson, parts=[{{"type": "explorer", "block": d}}, {{"type": "decisions", "blocks": qs}}])
    do("experience.publish", lesson=lesson)
services.apply(author, course.pk, "review.confirm", {{"keys": list(services.REVIEW_CHECKS)}})
course.refresh_from_db(); services.publish(author, course.pk, course.revision)
assign_all(course.pk)
print("E2E:" + json.dumps([str(course.pk), lesson]))
""")
    import json
    return json.loads(found)


def open_lesson(learner, course, language):
    page = learner.page
    page.goto(f"{learner.server}/learn/{course}/")
    page.locator(".contents a", has_text=WORDS[language]["lessons"][0]).first.click()
    return page


def answer(question, choice):
    question.locator(".choice").nth(choice).click()
    question.locator(".button").click()


@pytest.mark.parametrize("language", ["ar", "en"])
def test_an_employee_goes_through_the_path_of_decisions_and_the_explorer(browser, server, language):  # noqa: F811
    t, w = strings(language), WORDS[language]
    course, _ = lesson_course(server, language)
    learner = Learner(browser, server, f"learner-parts-{language}", language).sign_in()
    page = open_lesson(learner, course, language)
    page.emulate_media(reduced_motion="no-preference")
    # The details explorer: the lesson's own items, one at a time, with what was read.
    explorer = page.locator(".explorer")
    expect(page.locator(".unfold")).to_be_hidden()
    expect(explorer.locator(".explorer__item")).to_have_text(ITEMS[language])
    expect(explorer.locator(".explorer__count")).to_have_text(t["x_explored"].replace("{n}", "0").replace("{total}", "3"))
    explorer.locator(".explorer__item").nth(1).click()
    expect(explorer.locator(".explorer__title")).to_have_text(ITEMS[language][1])
    expect(explorer.locator(".explorer__panel")).to_contain_text(w["text"])
    expect(explorer.locator(".explorer__item").nth(1)).to_have_attribute("aria-expanded", "true")
    explorer.locator(".explorer__item").nth(2).focus()
    page.keyboard.press("Enter")
    expect(explorer.locator(".explorer__title")).to_have_text(ITEMS[language][2])
    expect(explorer.locator(".explorer__item").nth(1)).to_have_attribute("aria-expanded", "false")
    expect(explorer.locator(".explorer__count")).to_have_text(t["x_explored"].replace("{n}", "2").replace("{total}", "3"))
    # The path: one node per decision, each situation says where it stands.
    path = page.locator("nav.decisions")
    expect(path).to_have_attribute("aria-label", t["x_path"])
    nodes = path.locator(".decisions__node")
    expect(nodes).to_have_count(3)
    questions = page.locator("[data-activity=question]")
    for n in range(3):
        expect(questions.nth(n).locator(".decisions__case")).to_have_text(t["x_case"].replace("{n}", str(n + 1)).replace("{total}", "3"))
    expect(page.locator(".decisions__summary")).to_be_hidden()
    expect(page.locator(".decisions__next").first).to_be_hidden()
    # A decision that came out right, then one to rethink: the path and the summary say so in words.
    done = "() => document.querySelector('.track i.is-here').style.getPropertyValue('--done')"
    answer(questions.nth(0), 2)
    expect(nodes.nth(0)).to_have_attribute("data-state", "right")
    expect(nodes.nth(0)).to_have_attribute("aria-label", re.compile(t["x_right"]))
    assert page.evaluate(done) != "0"  # the lesson's own activity was answered and counted as always
    onward = page.locator(".decisions__next").first
    expect(onward).to_be_visible()
    onward.click()
    assert page.evaluate("document.activeElement.classList.contains('decisions__case')")
    expect(page.locator(":focus")).to_have_text(t["x_case"].replace("{n}", "2").replace("{total}", "3"))
    answer(questions.nth(1), 0)
    expect(nodes.nth(1)).to_have_attribute("data-state", "wrong")
    summary = page.locator(".decisions__summary")
    expect(summary).to_be_visible()
    lines = summary.locator(".decisions__line")
    expect(lines.nth(0).locator(".decisions__state")).to_have_text(t["x_right"])
    expect(lines.nth(0).locator(".decisions__chosen")).to_have_text(w["item"] + " 1")
    expect(lines.nth(1).locator(".decisions__state")).to_have_text(t["x_wrong"])
    expect(lines.nth(2).locator(".decisions__state")).to_have_text(t["x_open"])
    lines.nth(1).locator("a").click()  # back to the decision to rethink
    expect(page.locator(":focus")).to_have_text(t["x_case"].replace("{n}", "2").replace("{total}", "3"))
    questions.nth(1).locator(".button").click()  # try again
    expect(nodes.nth(1)).to_have_attribute("data-state", "open")
    answer(questions.nth(1), 2)
    expect(nodes.nth(1)).to_have_attribute("data-state", "right")
    # Seen again later, the path shows where each decision ended.
    page.reload()
    expect(page.locator(".decisions__node").nth(0)).to_have_attribute("data-state", "right")
    expect(page.locator(".decisions__node").nth(1)).to_have_attribute("data-state", "right")
    expect(page.locator(".decisions__node").nth(2)).to_have_attribute("data-state", "open")
    page.emulate_media(reduced_motion="reduce")  # contrast is measured at rest, not halfway through a fade
    scan(page, f"{language} the path of decisions and the explorer")
    page.locator(".explorer__item").nth(0).click()
    shot(page, f"parts-{language}-desktop")
    learner.done()


def test_the_parts_on_a_phone_with_less_motion(browser, server):  # noqa: F811
    course, _ = lesson_course(server, "ar")
    learner = Learner(browser, server, "learner-parts-phone", "ar", "mobile").sign_in()  # the suites ask for less motion
    page = open_lesson(learner, course, "ar")
    for width in (390, 320):
        page.set_viewport_size({"width": width, "height": 800})
        expect(page.locator(".decisions__node")).to_have_count(3)
        no_sideways_scroll(page, f"the parts on a phone {width}")
    page.locator(".explorer__item").nth(0).click()
    answer(page.locator("[data-activity=question]").nth(0), 2)
    expect(page.locator(".decisions__node").nth(0)).to_have_attribute("data-state", "right")
    page.wait_for_timeout(50)
    assert page.evaluate("document.getAnimations().filter((a) => a.playState === 'running').length") == 0
    no_sideways_scroll(page, "the parts on a phone after answering")
    shot(page, "parts-ar-phone")
    scan(page, "the parts on a phone")
    learner.done()


def test_an_author_builds_previews_and_publishes_an_experience_without_code(browser, server):  # noqa: F811
    course, lesson = lesson_course(server, "ar", parts=False, languages=["ar", "en"])
    t = strings("ar")
    author = Author(browser, server, "gallery", "ar").sign_in()
    page = author.page
    page.goto(f"{server}/studio/courses/{course}/#lesson/{lesson}")
    editor = page.locator(".experience-editor")
    expect(editor.locator("h3")).to_have_text(t["e_title"])
    expect(editor.locator(".experience-editor__state")).to_have_text(t["e_state_none"])
    expect(editor.locator(".experience-editor__empty")).to_be_visible()
    add = editor.locator(".experience-editor__add")
    expect(add.locator("button")).to_have_text([t["e_type_decisions"], t["e_type_explorer"], t["e_type_channel"], t["e_type_rewrite"]])
    # A path of decisions: every situation of the lesson is offered, all chosen to begin with.
    add.get_by_role("button", name=t["e_type_decisions"]).click()
    part = editor.locator(".experience-part").nth(0)
    expect(part.locator("input[type=checkbox]")).to_have_count(3)
    expect(part.locator("input[type=checkbox]:checked")).to_have_count(3)
    expect(page.locator(":focus")).to_have_text(re.compile(t["e_type_decisions"]))  # the keyboard lands on the new part
    expect(editor.locator(".experience-editor__state")).to_have_text(t["e_state_draft"])
    expect(add.get_by_role("button", name=t["e_type_decisions"])).to_have_count(0)  # one path per lesson
    part.locator("input[type=checkbox]").nth(1).uncheck()
    part.locator("input[type=checkbox]").nth(2).uncheck()
    expect(part.locator(".experience-part__issues")).to_have_text(t["e_problem_decisions_blocks"])
    expect(editor.get_by_role("button", name=t["e_publish"])).to_be_disabled()
    expect(page.locator(":focus")).to_have_attribute("type", "checkbox")  # still where the author was
    part.locator("input[type=checkbox]").nth(1).check()
    expect(part.locator(".experience-part__issues")).to_have_count(0)
    # The details explorer, then moved first.
    add.get_by_role("button", name=t["e_type_explorer"]).click()
    expect(editor.locator(".experience-part")).to_have_count(2)
    editor.locator(".experience-part").nth(1).get_by_role("button", name=t["move_up"]).click()
    expect(editor.locator(".experience-part").nth(0)).to_have_attribute("data-type", "explorer")
    # A channel map in a situation: a route for each option and the real party in both languages of the course.
    add.get_by_role("button", name=t["e_type_channel"]).click()
    channel = editor.locator(".experience-part").nth(2)
    issues = channel.locator(".experience-part__issues li")
    expect(issues).to_have_text([t["e_problem_channel_routes"], t["e_problem_real_missing"]])
    routes = channel.locator("select").filter(has=page.locator("option[value=known]"))
    expect(routes).to_have_count(3)
    for n, route in enumerate(("same", "act", "known")):
        routes.nth(n).select_option(route)
        author.saved()
    real = channel.get_by_label(t["e_real"])
    real.click()
    page.keyboard.type("طرف تجريبي", delay=60)
    author.saved()
    expect(real).to_have_value("طرف تجريبي")
    expect(issues).to_have_text([t["e_problem_real_missing"]])  # English is still to be written
    channel.get_by_role("button", name=t["e_duplicate"]).click()
    expect(editor.locator(".experience-part")).to_have_count(4)
    editor.locator(".experience-part").nth(3).get_by_role("button", name=re.compile(t["e_type_channel"])).click()  # remove the copy
    expect(editor.locator(".experience-part")).to_have_count(3)
    page.locator(".writing__one[lang=en]").click()  # writing the English text now
    channel = editor.locator(".experience-part").nth(2)
    expect(channel.get_by_label(t["e_real"])).to_have_value("")
    expect(channel.get_by_label(t["e_question"])).not_to_have_value("")  # the situation stays chosen in every language
    expect(editor).not_to_contain_text("null")
    channel.get_by_label(t["e_real"]).fill("a placeholder party")
    author.saved()
    expect(editor.locator(".experience-part__issues")).to_have_count(0)
    scan(page, "the experience editor")
    shot(page, "designer-en-writing")
    # The preview shows the draft as the employee will see it, before anything is published.
    preview = author.context.new_page()
    preview.goto(f"{server}/studio/courses/{course}/preview/{lesson}/")
    expect(preview.locator(".explorer")).to_be_visible()
    expect(preview.locator(".decisions__node")).to_have_count(2)
    expect(preview.locator(".channels")).to_have_count(1)
    preview.close()
    # Published: employees see it at once, since the lesson itself is already published.
    editor.get_by_role("button", name=t["e_publish"]).click()
    expect(editor.locator(".experience-editor__state")).to_have_text(t["e_state_live"])
    expect(editor.get_by_role("button", name=t["e_publish"])).to_be_disabled()
    editor.scroll_into_view_if_needed()
    if os.environ.get("E2E_SCREENSHOTS"):  # the panel as the author sees it on screen, not the whole page
        page.screenshot(path=os.path.join(os.environ["E2E_SCREENSHOTS"], "designer-published.png"))
    learner = Learner(browser, server, "learner-built", "ar").sign_in()
    seen = open_lesson(learner, course, "ar")
    expect(seen.locator(".decisions__node")).to_have_count(2)
    expect(seen.locator(".explorer__item")).to_have_count(3)
    expect(seen.locator(".channels")).to_have_count(1)
    learner.done()
    # A change in the draft can be taken back to what is published.
    editor.locator(".experience-part").nth(0).get_by_role("button", name=re.compile(t["e_type_explorer"])).click()
    expect(editor.locator(".experience-editor__state")).to_have_text(t["e_state_draft"])
    editor.get_by_role("button", name=t["e_discard"]).click()
    expect(editor.locator(".experience-part")).to_have_count(3)
    expect(editor.locator(".experience-editor__state")).to_have_text(t["e_state_live"])
    author.done()
