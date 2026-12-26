"""Designed experiences in a real browser after the creative refoundation (docs/academy/refoundation/experiences-review.md):
the retired path and explorer stay stored but are not shown, so an employee goes through the lesson's own question
index and decision points; an author builds, previews and publishes a kept part (the channel map) without code. The
words are placeholders made up for the test."""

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
    """A published course whose first lesson has details and three situations; with `parts`, an experience made of the
    two retired types (a path of decisions and the details explorer) is stored and published, as it was before."""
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
def test_retired_parts_stay_stored_and_the_lesson_shows_its_own_forms(browser, server, language):  # noqa: F811
    w = WORDS[language]
    course, _ = lesson_course(server, language)
    learner = Learner(browser, server, f"learner-parts-{language}", language).sign_in()
    page = open_lesson(learner, course, language)
    # Nothing of the retired path or explorer is drawn, and no experience script is loaded for them.
    expect(page.locator(".decisions, .explorer")).to_have_count(0)
    expect(page.locator("#lesson-experience")).to_have_count(0)
    # The details are the lesson's own question index; each opens in place.
    index = page.locator(".unfold")
    expect(index.locator("summary")).to_have_text(ITEMS[language])
    index.locator("summary").nth(1).click()
    expect(index.locator("details").nth(1)).to_contain_text(w["text"])
    # Each situation is a decision point; the answer is marked and counted as always.
    questions = page.locator("[data-activity=question]")
    expect(questions).to_have_count(3)
    done = "() => document.querySelector('.track i.is-here').style.getPropertyValue('--done')"
    answer(questions.nth(0), 2)
    expect(questions.nth(0).locator(".result")).to_have_attribute("data-passed", "true")
    expect(questions.nth(0).locator(".choice[data-mark=right]")).to_have_count(1)
    assert page.evaluate(done) not in ("", "0")
    answer(questions.nth(1), 0)
    expect(questions.nth(1).locator(".result")).to_have_attribute("data-passed", "false")
    expect(questions.nth(1).locator(".choice[data-mark=wrong] .choice__why")).to_have_count(1)
    page.reload()  # seen again later, each decision is where it ended
    expect(page.locator("[data-activity=question]").nth(0).locator(".result")).to_have_attribute("data-passed", "true")
    scan(page, f"{language} a lesson whose retired parts are stored")
    shot(page, f"parts-{language}-desktop")
    learner.done()


def test_the_lesson_on_a_phone_with_less_motion(browser, server):  # noqa: F811
    course, _ = lesson_course(server, "ar")
    learner = Learner(browser, server, "learner-parts-phone", "ar", "mobile").sign_in()  # the suites ask for less motion
    page = open_lesson(learner, course, "ar")
    for width in (390, 320):
        page.set_viewport_size({"width": width, "height": 800})
        no_sideways_scroll(page, f"the lesson on a phone {width}")
    answer(page.locator("[data-activity=question]").nth(0), 2)
    expect(page.locator("[data-activity=question]").nth(0).locator(".result")).to_have_attribute("data-passed", "true")
    page.wait_for_timeout(50)
    assert page.evaluate("document.getAnimations().filter((a) => a.playState === 'running').length") == 0
    no_sideways_scroll(page, "the lesson on a phone after answering")
    shot(page, "parts-ar-phone")
    scan(page, "the lesson on a phone")
    learner.done()


def test_an_author_builds_previews_and_publishes_a_channel_map_without_code(browser, server):  # noqa: F811
    course, lesson = lesson_course(server, "ar", parts=False, languages=["ar", "en"])
    t = strings("ar")
    author = Author(browser, server, "gallery", "ar").sign_in()
    page = author.page
    page.goto(f"{server}/studio/courses/{course}/#lesson/{lesson}")
    editor = page.locator(".experience-editor")
    expect(editor.locator("h3")).to_have_text(t["e_title"])
    expect(editor.locator(".experience-editor__state")).to_have_text(t["e_state_none"])
    add = editor.locator(".experience-editor__add")
    # Only kept types are offered, and only those this lesson's blocks can carry (situations, no notices).
    expect(add.locator("button")).to_have_text([t["e_type_channel"], t["e_type_rewrite"]])
    add.get_by_role("button", name=t["e_type_channel"]).click()
    channel = editor.locator(".experience-part").nth(0)
    expect(page.locator(":focus")).to_have_text(re.compile(t["e_type_channel"]))  # the keyboard lands on the new part
    expect(editor.locator(".experience-editor__state")).to_have_text(t["e_state_draft"])
    issues = channel.locator(".experience-part__issues li")
    expect(issues).to_have_text([t["e_problem_channel_routes"], t["e_problem_real_missing"]])
    expect(editor.get_by_role("button", name=t["e_publish"])).to_be_disabled()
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
    expect(editor.locator(".experience-part")).to_have_count(2)
    editor.locator(".experience-part").nth(1).get_by_role("button", name=re.compile(t["e_type_channel"])).click()  # remove the copy
    expect(editor.locator(".experience-part")).to_have_count(1)
    page.locator(".writing__one[lang=en]").click()  # writing the English text now
    channel = editor.locator(".experience-part").nth(0)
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
    expect(preview.locator(".channels")).to_have_count(1)
    preview.close()
    editor.get_by_role("button", name=t["e_publish"]).click()
    expect(editor.locator(".experience-editor__state")).to_have_text(t["e_state_live"])
    expect(editor.get_by_role("button", name=t["e_publish"])).to_be_disabled()
    if os.environ.get("E2E_SCREENSHOTS"):
        editor.scroll_into_view_if_needed()
        page.screenshot(path=os.path.join(os.environ["E2E_SCREENSHOTS"], "designer-published.png"))
    learner = Learner(browser, server, "learner-built", "ar").sign_in()
    seen = open_lesson(learner, course, "ar")
    expect(seen.locator(".channels")).to_have_count(1)
    learner.done()
    # A change in the draft can be taken back to what is published.
    editor.locator(".experience-part").nth(0).get_by_role("button", name=re.compile(t["e_type_channel"])).click()
    expect(editor.locator(".experience-editor__state")).to_have_text(t["e_state_draft"])
    editor.get_by_role("button", name=t["e_discard"]).click()
    expect(editor.locator(".experience-part")).to_have_count(1)
    expect(editor.locator(".experience-editor__state")).to_have_text(t["e_state_live"])
    author.done()
