"""The channel map (docs/academy/experience/verification-lab.md) in a real browser, over a lesson shaped like
"real and formal verification": two situations, two notices, steps and a closing notice. The words are placeholders
made up for the test. The lesson's own activities answer as always: the map only shows where each decision leads."""

import secrets

import pytest
from playwright.sync_api import expect
from test_learner import COURSE, WORDS, Learner
from test_studio import manage_shell, no_sideways_scroll, scan, server  # noqa: F401

WAYS = {"ar": ["طريقة أولى تجريبية", "طريقة ثانية تجريبية"], "en": ["A first placeholder way", "A second placeholder way"]}


def channel_lesson(server, language):
    w = WORDS[language]
    title = f"{w['course']} {secrets.token_hex(2)}"
    return manage_shell(server, COURSE + f"""
import json
from apps.courses.models import LessonExperience
w = {w!r}
ways = {WAYS[language]!r}
course = services.create_course(author, {title!r}, {language!r})
def do(op, **payload): return services.apply(author, course.pk, op, payload)
def add(lesson, kind, data):
    pk = do("block.add", lesson=lesson, kind=kind)["focus"]["id"]; do("block.update", id=pk, revision=0, data=data); return pk
do("course.update", revision=0, data={{"title": {title!r}, "goal": w["goal"], "language": {language!r}, "minutes": 10, "scored": False}})
lesson = do("lesson.add", title=w["lessons"][0])["focus"]["id"]
def ask(n):
    return {{"prompt": w["q"] + " " + str(n), "situation": w["situation"] + " " + str(n), "required": False, "options": [
        {{"key": "a", "text": w["options"][0] + " " + str(n), "feedback": w["why"] + " a" + str(n)}},
        {{"key": "b", "text": w["options"][1] + " " + str(n), "feedback": w["why"] + " b" + str(n)}},
        {{"key": "c", "text": w["item"] + " " + str(n), "feedback": w["why"] + " c" + str(n), "correct": True}}]}}
q1 = add(lesson, "question", ask(1))
n1 = add(lesson, "notice", {{"html": "<p>" + ways[0] + "</p><p>" + w["text"] + " 1</p>"}})
n2 = add(lesson, "notice", {{"html": "<p>" + ways[1] + "</p><p>" + w["text"] + " 2</p>"}})
add(lesson, "steps", {{"items": [{{"text": w["item"] + " " + str(n)}} for n in (1, 2, 3)]}})
q2 = add(lesson, "question", ask(2))
n3 = add(lesson, "notice", {{"html": "<p>" + w["module"] + "</p><p>" + w["say"] + "</p>"}})
add(lesson, "sources", {{"items": [{{"key": "s", "title": w["text"], "publisher": w["module"], "url": "https://example.test/source", "date": "2026"}}]}})
services.apply(author, course.pk, "review.confirm", {{"keys": list(services.REVIEW_CHECKS)}})
course.refresh_from_db(); services.publish(author, course.pk, course.revision)
assign_all(course.pk)
party = {{"ar": "طرف تجريبي", "en": "a placeholder party"}}
do("experience.save", lesson=str(lesson), parts=[  # as an author builds it in the Creation Center
    {{"type": "channel", "block": str(q1), "real": party, "routes": {{"c": "known", "b": "same", "a": "same"}}}},
    {{"type": "compare", "blocks": [str(n1), str(n2)], "real": party}},
    {{"type": "channel", "block": str(q2), "real": party, "routes": {{"c": "known", "b": "same", "a": "act"}}}},
    {{"type": "rule", "block": str(n3), "real": party}}])
do("experience.publish", lesson=str(lesson))
assert LessonExperience.objects.get(lesson_id=str(lesson)).config["parts"]
print("E2E:" + str(course.pk))
""")


def route(locator):
    return locator.evaluate("(f) => f.dataset.route")


@pytest.mark.parametrize("language", ["ar", "en"])
def test_the_channel_map_follows_the_lesson_from_message_to_comparison(browser, server, language):  # noqa: F811
    w = WORDS[language]
    course = channel_lesson(server, language)
    learner = Learner(browser, server, f"learner-map-{language}", language).sign_in()
    page = learner.page
    page.emulate_media(reduced_motion="no-preference")
    page.goto(f"{server}/learn/{course}/")
    page.locator(".contents a", has_text=w["lessons"][0]).first.click()
    maps = page.locator(".channels")
    expect(maps).to_have_count(3)  # two situations and the comparison; the stored rule part is retired
    done = "() => document.querySelector('.track i.is-here').style.getPropertyValue('--done')"
    q1, q2 = page.locator("[data-activity=question]").nth(0), page.locator("[data-activity=question]").nth(1)
    m1 = q1.locator(".channels")
    m1.scroll_into_view_if_needed()
    expect(m1).to_have_attribute("data-route", "arrive")  # the message arrives once the map is seen
    # A reply: back through the message's own channel, told with that option's own feedback.
    q1.locator(".choice").nth(1).click()
    q1.locator(".button").click()
    expect(m1).to_have_attribute("data-route", "same")
    expect(m1.locator(".channels__caption")).to_have_text(w["why"] + " b1")
    assert page.evaluate(done) != "0"  # the lesson's own activity was answered and counted as always
    q1.locator(".button").click()  # try again
    expect(m1).to_have_attribute("data-route", "arrive")
    q1.locator(".choice").nth(2).click()
    q1.locator(".button").click()
    expect(q1.locator(".result")).to_have_attribute("data-passed", "true")
    expect(m1).to_have_attribute("data-route", "known")
    expect(m1.locator(".channels__caption")).to_have_text(w["why"] + " c1")
    # After the two notices: both ways explored, by keyboard, in the notices' own words.
    compare = page.locator(".channels--compare")
    expect(page.locator(".notice").nth(1)).to_be_visible()
    assert page.evaluate("(f) => f.previousElementSibling.classList.contains('notice')", compare.element_handle())
    ways = compare.locator(".channels__way")
    expect(ways).to_have_text(WAYS[language])
    ways.nth(0).focus()
    page.keyboard.press("Enter")
    expect(compare).to_have_attribute("data-route", "formal")
    expect(ways.nth(0)).to_have_attribute("aria-pressed", "true")
    expect(compare.locator(".channels__caption")).to_have_text(w["text"] + " 1")
    page.keyboard.press("Tab")
    page.keyboard.press("Enter")
    expect(compare).to_have_attribute("data-route", "real")
    expect(compare.locator(".channels__caption")).to_have_text(w["text"] + " 2")
    # The second situation: acting on the message goes straight to whoever sent it.
    m2 = q2.locator(".channels")
    m2.scroll_into_view_if_needed()
    q2.locator(".choice").nth(0).click()
    q2.locator(".button").click()
    expect(m2).to_have_attribute("data-route", "act")
    expect(m2.locator(".channels__caption")).to_have_text(w["why"] + " a2")
    # The rule layer is retired (refoundation/experiences-review.md): its stored part shows nothing, and the lesson's own
    # closing notice carries the rule.
    expect(page.locator(".channels--rule")).to_have_count(0)
    expect(page.locator(".notice--closing")).to_contain_text(w["say"])
    # Seen again later, the map shows each decision where it ended, without replaying.
    page.reload()
    expect(page.locator("[data-activity=question]").nth(0).locator(".channels")).to_have_attribute("data-route", "known")
    expect(page.locator("[data-activity=question]").nth(1).locator(".channels")).to_have_attribute("data-route", "act")
    learner.done()


def test_the_channel_map_on_a_phone_with_less_motion_and_a_screen_reader_in_mind(browser, server):  # noqa: F811
    w = WORDS["ar"]
    course = channel_lesson(server, "ar")
    learner = Learner(browser, server, "learner-map-phone", "ar", "mobile").sign_in()  # the suites ask for less motion
    page = learner.page
    page.goto(f"{server}/learn/{course}/")
    page.locator(".contents a", has_text=w["lessons"][0]).first.click()
    expect(page.locator(".channels")).to_have_count(3)
    q1 = page.locator("[data-activity=question]").nth(0)
    q1.locator(".choice").nth(2).click()
    q1.locator(".button").click()
    expect(q1.locator(".channels")).to_have_attribute("data-route", "known")  # every state is simply there
    page.wait_for_timeout(50)
    assert page.evaluate("document.getAnimations().filter((a) => a.playState === 'running').length") == 0
    # The model is drawn for sighted readers; its words are the lesson's own and are read from the lesson itself.
    assert page.evaluate("[...document.querySelectorAll('.channels svg')].every((s) => s.getAttribute('aria-hidden') === 'true')")
    assert page.locator(".channels--compare .channels__caption").get_attribute("aria-live") == "polite"
    no_sideways_scroll(page, "the channel map on a phone")
    scan(page, "the channel map on a phone")
    learner.done()
