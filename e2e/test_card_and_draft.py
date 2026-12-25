"""The card that grows lesson by lesson and the draft that improves, in a real browser (docs/academy/experience/system.md):
an employee sees the rule of each lesson join the card of the earlier ones and a draft corrected by the right wording;
an author builds both in the Creation Center. The words are placeholders made up for the test."""

import json
import secrets

import pytest
from playwright.sync_api import expect
from conftest import shot
from test_learner import COURSE, WORDS, Learner
from test_studio import Author, manage_shell, no_sideways_scroll, scan, server  # noqa: F401

from apps.courses.strings import strings

RULES = {"ar": ["قاعدة أولى تجريبية", "قاعدة ثانية تجريبية"], "en": ["A first placeholder rule", "A second placeholder rule"]}
DRAFT = {"ar": "مسودة تقول عبارة تجريبية", "en": "A draft says a placeholder phrase"}


def card_course(server, language, parts=True):
    w = WORDS[language]
    title = f"{w['course']} {secrets.token_hex(2)}"
    found = manage_shell(server, COURSE + f"""
import json
w = {w!r}
rules = {RULES[language]!r}
course = services.create_course(author, {title!r}, {language!r})
def do(op, **payload): return services.apply(author, course.pk, op, payload)
def add(lesson, kind, data):
    pk = do("block.add", lesson=lesson, kind=kind)["focus"]["id"]; do("block.update", id=pk, revision=0, data=data); return pk
do("course.update", revision=0, data={{"title": {title!r}, "goal": w["goal"], "language": {language!r}, "minutes": 10, "scored": False}})
source = {{"items": [{{"key": "s", "title": w["text"], "publisher": w["module"], "url": "https://example.test/source", "date": "2026"}}]}}
first = do("lesson.add", title=w["lessons"][0])["focus"]["id"]
add(first, "text", {{"html": "<p>" + w["text"] + "</p>"}})
r1 = add(first, "notice", {{"html": "<p>" + w["module"] + " 1</p><p>" + rules[0] + "</p>"}})
add(first, "sources", source)
second = do("lesson.add", title=w["lessons"][1])["focus"]["id"]
q = add(second, "question", {{"prompt": w["q"], "situation": {DRAFT[language]!r} + "\\n" + w["situation"], "required": False, "options": [
    {{"key": "a", "text": w["options"][0], "feedback": w["why"] + " a"}},
    {{"key": "b", "text": w["item"], "feedback": w["why"] + " b", "correct": True}}]}})
r2 = add(second, "notice", {{"html": "<p>" + w["module"] + " 2</p><p>" + rules[1] + "</p>"}})
add(second, "sources", source)
if {parts!r}:
    do("experience.save", lesson=first, parts=[{{"type": "card", "block": r1, "earlier": []}}])
    do("experience.publish", lesson=first)
    do("experience.save", lesson=second, parts=[{{"type": "rewrite", "block": q, "line": 0}}, {{"type": "card", "block": r2, "earlier": [r1]}}])
    do("experience.publish", lesson=second)
services.apply(author, course.pk, "review.confirm", {{"keys": list(services.REVIEW_CHECKS)}})
course.refresh_from_db(); services.publish(author, course.pk, course.revision)
assign_all(course.pk)
print("E2E:" + json.dumps([str(course.pk), second]))
""")
    return json.loads(found)


@pytest.mark.parametrize("language", ["ar", "en"])
def test_the_card_grows_and_the_draft_improves(browser, server, language):  # noqa: F811
    t, w = strings(language), WORDS[language]
    course, _ = card_course(server, language)
    learner = Learner(browser, server, f"learner-card-{language}", language).sign_in()
    page = learner.page
    page.emulate_media(reduced_motion="no-preference")
    page.goto(f"{server}/learn/{course}/")
    page.locator(".contents a", has_text=w["lessons"][0]).first.click()
    first = page.locator(".rule-card")
    expect(first.locator(".rule-card__title")).to_have_text(t["x_card"])
    expect(first.locator(".rule-card__rule")).to_have_count(1)
    expect(page.locator(".notice")).to_be_hidden()  # its words are on the card
    page.goto(f"{server}/learn/{course}/")
    page.locator(".contents a", has_text=w["lessons"][1]).first.click()
    # The draft improves only with the right wording
    question = page.locator("[data-activity=question]")
    box = page.locator(".rewrite")
    expect(box).to_be_hidden()
    question.locator(".choice").nth(0).click()
    question.locator(".button").click()
    expect(question.locator(".result")).to_have_attribute("data-passed", "false")
    expect(box).to_be_hidden()
    question.locator(".button").click()  # try again
    question.locator(".choice").nth(1).click()
    question.locator(".button").click()
    expect(box).to_be_visible()
    expect(box.locator("del")).to_have_text(DRAFT[language])
    expect(box.locator("ins")).to_have_text(w["item"])
    # The card: the rule of the first lesson, then this lesson's rule joining it
    card = page.locator(".rule-card")
    card.scroll_into_view_if_needed()
    rules = card.locator(".rule-card__rule")
    expect(rules).to_have_count(2)
    expect(rules.nth(0)).to_have_text(RULES[language][0])
    expect(rules.nth(1).locator(".rule-card__badge")).to_have_text(t["x_card_new"])
    expect(rules.nth(1)).to_contain_text(RULES[language][1])
    expect(card).not_to_have_attribute("data-waiting", "")
    page.reload()  # seen again: the draft stays corrected
    expect(page.locator(".rewrite")).to_be_visible()
    page.emulate_media(reduced_motion="reduce")
    page.locator(".rule-card").scroll_into_view_if_needed()
    page.wait_for_function("() => document.getAnimations().every((a) => a.playState !== 'running')")  # contrast at rest
    scan(page, f"{language} the card and the draft")
    shot(page, f"card-{language}-desktop")
    page.set_viewport_size({"width": 320, "height": 720})
    no_sideways_scroll(page, f"{language} the card and the draft on a phone")
    shot(page, f"card-{language}-phone")
    learner.done()


def test_an_author_builds_the_card_and_the_draft_without_code(browser, server):  # noqa: F811
    course, lesson = card_course(server, "ar", parts=False)
    t = strings("ar")
    author = Author(browser, server, "gallery", "ar").sign_in()
    page = author.page
    page.goto(f"{server}/studio/courses/{course}/#lesson/{lesson}")
    editor = page.locator(".experience-editor")
    add = editor.locator(".experience-editor__add")
    add.get_by_role("button", name=t["e_type_card"]).click()
    part = editor.locator(".experience-part").nth(0)
    earlier = part.locator("input[type=checkbox]")
    expect(earlier).to_have_count(1)  # the rule of the lesson before this one
    expect(earlier).to_be_checked()
    expect(part).to_contain_text(RULES["ar"][0])
    add.get_by_role("button", name=t["e_type_rewrite"]).click()
    draft = editor.locator(".experience-part").nth(1)
    line = draft.get_by_label(t["e_rewrite_line"])
    expect(line.locator("option").nth(1)).to_have_text(DRAFT["ar"])
    line.select_option("0")
    author.saved()
    expect(editor.locator(".experience-part__issues")).to_have_count(0)
    scan(page, "the card and draft editor")
    editor.get_by_role("button", name=t["e_publish"]).click()
    expect(editor.locator(".experience-editor__state")).to_have_text(t["e_state_live"])
    preview = author.context.new_page()
    preview.goto(f"{server}/studio/courses/{course}/preview/{lesson}/")
    expect(preview.locator(".rule-card .rule-card__rule")).to_have_count(2)
    expect(preview.locator(".rewrite")).to_have_count(1)
    preview.close()
    author.done()
