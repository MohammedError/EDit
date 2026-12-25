"""The motion language of the lesson (docs/academy/visual/learning-motion.md) in a real browser: the arc of a lesson
told with motion where motion is welcome, and every state simply there where it is not.

Runs in the installed browser E2E_CHANNEL names, on its own server and throwaway database like the other suites. The
course is placeholder wording made up for the test.
"""

import secrets

from playwright.sync_api import expect
from test_learner import COURSE, WORDS, Learner
from test_studio import manage_shell, no_sideways_scroll, server  # noqa: F401

RUNNING = "() => document.getAnimations().map((a) => a.animationName || 'script')"
SCROLL_DRIVEN = "() => document.getAnimations().filter((a) => a.timeline && a.timeline.constructor.name !== 'DocumentTimeline').length"


def scene_course(server):
    """Lesson one tells: a text long enough to scroll, numbered steps and a notice. Lesson two decides: a scored
    question set in a situation, with the words that decide it."""
    w = WORDS["en"]
    title = f"Scene course {secrets.token_hex(2)}"
    return manage_shell(server, COURSE + f"""
w = {w!r}
course = services.create_course(author, {title!r}, "en")
def do(op, **payload): return services.apply(author, course.pk, op, payload)
def add(lesson, kind, data):
    pk = do("block.add", lesson=lesson, kind=kind)["focus"]["id"]; do("block.update", id=pk, revision=0, data=data)
do("course.update", revision=0, data={{"title": {title!r}, "goal": w["goal"], "language": "en", "minutes": 10, "scored": True, "pass_mark": 50}})
lessons = [do("lesson.add", title=x)["focus"]["id"] for x in w["lessons"][:2]]
add(lessons[0], "text", {{"html": "".join("<p>" + w["text"] + "</p>" for _ in range(14))}})
add(lessons[0], "steps", {{"items": [{{"text": w["item"] + " " + str(n)}} for n in (1, 2, 3)]}})
add(lessons[0], "notice", {{"html": "<p>" + w["text"] + "</p>"}})
add(lessons[1], "question", {{"prompt": w["q"], "attempts": 3, "explanation": w["why"], "situation": w["situation"], "cue": w["cue"],
                             "options": [{{"key": "a", "text": w["options"][0]}}, {{"key": "b", "text": w["options"][1], "correct": True}}]}})
source = {{"items": [{{"key": "s", "title": w["text"], "publisher": w["module"], "url": "https://example.test/source", "date": "2026"}}]}}
for x in lessons: add(x, "sources", source)
services.apply(author, course.pk, "review.confirm", {{"keys": list(services.REVIEW_CHECKS)}})
course.refresh_from_db(); services.publish(author, course.pk, course.revision)
assign_all(course.pk)
print("E2E:" + str(course.pk))
""")


def moving(browser, server, name):
    learner = Learner(browser, server, name, "en").sign_in()
    learner.page.emulate_media(reduced_motion="no-preference")
    return learner


def test_a_lesson_arrives_and_its_steps_are_drawn_by_the_reading(browser, server):  # noqa: F811
    w = WORDS["en"]
    course = scene_course(server)
    learner = moving(browser, server, "learner-arc")
    page = learner.page
    page.goto(f"{server}/learn/{course}/")
    page.locator(".contents a", has_text=w["lessons"][0]).first.click()
    expect(page.locator("h1")).to_have_text(w["lessons"][0])
    assert "dome-reveal" in page.evaluate(RUNNING)  # the title rises on arrival
    assert page.evaluate(SCROLL_DRIVEN) > 0  # scenes, the stems and the steps follow the reading
    number = "() => Number(getComputedStyle(document.querySelector('.steps li'), '::before').opacity)"
    page.wait_for_function(f"({number})() === 0")  # far below: not yet arrived (waits for the timeline to attach under load)
    page.locator(".steps").scroll_into_view_if_needed()
    page.wait_for_timeout(200)
    assert page.evaluate(number) == 1  # in view: landed
    assert page.evaluate("getComputedStyle(document.querySelector('.lesson-bar')).position") == "sticky"
    assert page.evaluate("Math.round(document.querySelector('.lesson-bar').getBoundingClientRect().top)") == 0
    no_sideways_scroll(page, "a moving lesson")
    learner.done()


def test_a_decision_is_answered_in_one_short_sequence(browser, server):  # noqa: F811
    w = WORDS["en"]
    course = scene_course(server)
    learner = moving(browser, server, "learner-decide")
    page = learner.page
    page.goto(f"{server}/learn/{course}/")
    page.locator(".contents a", has_text=w["lessons"][1]).first.click()
    form = page.locator("[data-activity=question]")
    done = "() => document.querySelector('.track i.is-here').style.getPropertyValue('--done')"
    assert page.evaluate(done) == "0"
    button = form.locator(".button")
    assert button.evaluate("(b) => getComputedStyle(b).backgroundColor") == "rgb(255, 255, 255)"  # nothing to check yet
    form.locator(".choice").first.click()
    expect(button).to_have_css("background-color", "rgb(13, 65, 112)")  # stands up in navy
    button.click()
    expect(form.locator(".result")).to_have_attribute("data-passed", "false")
    assert "edge-draw" in page.evaluate(RUNNING)  # the wrong choice is outlined from where its sentence starts
    assert form.locator(".choice[data-mark=wrong][data-now]").count() == 1
    assert page.evaluate(done) == "1"  # the lesson's one activity is answered: its part of the line is full
    button.click()  # try again
    form.locator(".choice").nth(1).click()
    button.click()
    expect(form.locator(".result")).to_have_attribute("data-passed", "true")
    expect(form.locator("mark.cue")).to_have_text(w["cue"])
    assert form.locator(".activity__situation[data-met]").count() == 1  # the answer and the scene meet
    expect(page.locator(".onward")).to_have_attribute("data-ready", "now")  # done in this visit: the way on is marked
    assert "ring-ready" in page.evaluate(RUNNING)
    page.reload()
    expect(page.locator(".onward")).to_have_attribute("data-ready", "still")  # seen again later: no ring
    assert form.locator("[data-now]").count() == 0 and form.locator(".activity__situation[data-met]").count() == 0
    learner.done()


def test_with_less_motion_every_state_is_simply_there(browser, server):  # noqa: F811
    w = WORDS["en"]
    course = scene_course(server)
    learner = Learner(browser, server, "learner-still", "en").sign_in()  # the suites' learners ask for less motion
    page = learner.page
    page.goto(f"{server}/learn/{course}/")
    page.locator(".contents a", has_text=w["lessons"][0]).first.click()
    expect(page.locator("h1")).to_have_text(w["lessons"][0])
    assert page.evaluate("document.getAnimations().length") == 0
    assert page.evaluate("[...document.querySelectorAll('#flow > *, .steps li')].every((e) => getComputedStyle(e).opacity === '1')")
    assert page.evaluate("Number(getComputedStyle(document.querySelector('.steps li'), '::before').opacity)") == 1
    page.goto(f"{server}/learn/{course}/")
    page.locator(".contents a", has_text=w["lessons"][1]).first.click()
    form = page.locator("[data-activity=question]")
    form.locator(".choice").first.click()
    form.locator(".button").click()
    expect(form.locator(".result")).to_have_attribute("data-passed", "false")
    page.wait_for_timeout(50)
    assert page.evaluate("document.getAnimations().filter((a) => a.playState === 'running').length") == 0
    assert form.locator(".choice[data-mark=wrong]").evaluate("(c) => getComputedStyle(c, '::after').clipPath") == "none"  # drawn whole
    learner.done()


def test_a_procedure_is_practised_from_memory(browser, server):  # noqa: F811
    """Under numbered steps: the steps shuffled, chosen one by one with the keyboard or a tap, checked against the
    lesson's own order, which comes back after a wrong attempt. Practice only: the lesson's progress does not move."""
    w = WORDS["en"]
    course = scene_course(server)
    learner = moving(browser, server, "learner-practice")
    page = learner.page
    page.goto(f"{server}/learn/{course}/")
    page.locator(".contents a", has_text=w["lessons"][0]).first.click()
    done = "() => document.querySelector('.track i.is-here').style.getPropertyValue('--done')"
    before = page.evaluate(done)
    steps = [f"{w['item']} {n}" for n in (1, 2, 3)]
    start = page.locator(".practice__start")
    start.scroll_into_view_if_needed()
    start.click()
    expect(page.locator(".procedure > .steps")).to_be_hidden()  # the order is what is recalled
    pieces = page.locator(".practice__piece")
    expect(pieces).to_have_count(3)
    assert pieces.all_inner_texts() != steps  # never already in order
    # A wrong attempt, by keyboard: the first piece offered, then the rest.
    page.keyboard.press("Enter")  # focus starts on the first piece
    expect(page.locator(".practice__said")).to_have_text("Placed in position 1")
    order = [page.locator(".practice__answer li").first.inner_text()]
    while page.locator(".practice__piece:visible").count():
        nxt = page.locator(".practice__piece:visible").first
        order.append(nxt.inner_text())
        nxt.click()
    page.locator(".practice__check").click()
    right = sum(a == b for a, b in zip(order, steps))
    status = page.locator(".practice__said")
    expect(status).to_have_text("Every step is in its place" if right == 3 else f"{right} of 3 in their place")
    if right < 3:
        expect(page.locator(".practice__order li")).to_have_text(steps)  # the right order comes back
        expect(page.locator(".practice__answer li[data-mark=wrong]")).to_have_count(3 - right)
    # Again, in the right order, with an undo on the way.
    page.locator(".practice__again").click()
    page.locator(".practice__piece", has_text=steps[1]).click()
    page.locator(".practice__undo").click()
    for text in steps:
        page.locator(".practice__piece", has_text=text).click()
    page.locator(".practice__check").click()
    expect(page.locator(".practice__said")).to_have_text("Every step is in its place")
    expect(page.locator(".practice__answer li[data-mark=right]")).to_have_count(3)
    assert page.evaluate(done) == before  # practice counts toward nothing
    no_sideways_scroll(page, "practising a procedure")
    learner.done()


SCENARIO = """
scenario = {"scenes": [{"key": "start", "text": w["situation"]}, {"key": "next", "text": w["text"]},
                       {"key": "good", "text": w["passed"], "ending": "good"}, {"key": "poor", "text": w["again"], "ending": "poor"}],
            "choices": [{"key": "a", "scene": "start", "text": w["options"][0], "feedback": w["why"] + " 1", "to": "next"},
                        {"key": "b", "scene": "start", "text": w["options"][1], "feedback": w["why"] + " 2", "to": "poor"},
                        {"key": "c", "scene": "next", "text": w["item"] + " 1", "feedback": w["why"] + " 3", "to": "good"},
                        {"key": "d", "scene": "next", "text": w["item"] + " 2", "feedback": w["why"] + " 4", "to": "poor"}]}
"""


def test_a_branching_scenario_is_played_to_either_outcome(browser, server):  # noqa: F811
    """A decision leads to what follows from it and to the next scene, until an outcome; the path taken is shown and
    another can be tried. Practice: the lesson's progress does not move."""
    w = WORDS["en"]
    title = f"Scenario course {secrets.token_hex(2)}"
    course = manage_shell(server, COURSE + f"""
w = {w!r}
course = services.create_course(author, {title!r}, "en")
def do(op, **payload): return services.apply(author, course.pk, op, payload)
def add(lesson, kind, data):
    pk = do("block.add", lesson=lesson, kind=kind)["focus"]["id"]; do("block.update", id=pk, revision=0, data=data)
do("course.update", revision=0, data={{"title": {title!r}, "goal": w["goal"], "language": "en", "minutes": 10}})
lesson = do("lesson.add", title=w["lessons"][0])["focus"]["id"]
{SCENARIO}
add(lesson, "scenario", scenario)
add(lesson, "sources", {{"items": [{{"key": "s", "title": w["text"], "publisher": w["module"], "url": "https://example.test/source", "date": "2026"}}]}})
services.apply(author, course.pk, "review.confirm", {{"keys": list(services.REVIEW_CHECKS)}})
course.refresh_from_db(); services.publish(author, course.pk, course.revision)
assign_all(course.pk)
print("E2E:" + str(course.pk))
""")
    learner = moving(browser, server, "learner-scenario")
    page = learner.page
    page.goto(f"{server}/learn/{course}/")
    page.locator(".contents a", has_text=w["lessons"][0]).first.click()
    done = "() => document.querySelector('.track i.is-here').style.getPropertyValue('--done')"
    before = page.evaluate(done)
    card = page.locator(".scenario__card")
    expect(page.locator(".scenario__map")).to_be_hidden()  # the readable list gives way to the player
    expect(card.locator(".scenario__step")).to_have_text("Scene 1")
    expect(card.locator(".scenario__text")).to_have_text(w["situation"])
    # The poorer decision, by keyboard: what follows unfolds, and the way on takes the focus.
    card.locator(".scenario__option", has_text=w["options"][1]).focus()
    page.keyboard.press("Enter")
    expect(card.locator(".scenario__consequence")).to_have_text(w["why"] + " 2")
    expect(card.locator(".scenario__option[data-chosen]")).to_have_attribute("aria-pressed", "true")
    expect(page.locator(".scenario__continue")).to_be_focused()
    page.keyboard.press("Enter")
    expect(card).to_have_attribute("data-ending", "poor")
    expect(card.locator(".scenario__outcome")).to_have_text("An outcome to rethink")
    expect(card.locator(".scenario__path li")).to_have_count(1)
    # Another path, through the second scene to the good outcome.
    page.locator(".scenario__again").click()
    expect(card.locator(".scenario__step")).to_have_text("Scene 1")
    card.locator(".scenario__option", has_text=w["options"][0]).click()
    page.locator(".scenario__continue").click()
    expect(card.locator(".scenario__step")).to_have_text("Scene 2")
    expect(card.locator(".scenario__text")).to_be_focused()  # the new scene is where the reading goes on
    card.locator(".scenario__option", has_text=w["item"] + " 1").click()
    page.locator(".scenario__continue").click()
    expect(card).to_have_attribute("data-ending", "good")
    expect(card.locator(".scenario__outcome")).to_have_text("A good outcome")
    expect(card.locator(".scenario__path li")).to_have_count(2)
    assert page.evaluate(done) == before  # practice counts toward nothing
    no_sideways_scroll(page, "a branching scenario")
    learner.done()
