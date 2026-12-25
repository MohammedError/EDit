"""Course creation in exactly five steps (docs/academy/studio/five-steps.md), tested as a non-technical author would use
it: start a course, go through the five steps, leave and come back to the draft, edit it, preview it, publish it under
the existing permissions, recover from a mistake, on a computer and on a phone. Set MEASURE_OUT to a file path to keep
the measurements (fields, decisions, actions, time) the documentation reports."""

import json
import os
import re
import time

from playwright.sync_api import expect
from test_studio import Author, manage_shell, no_sideways_scroll, scan, server  # noqa: F401

STEPS = ["about", "content", "assess", "review", "publish"]
COUNT = """() => {
  const vis = (e) => !!(e.offsetWidth || e.offsetHeight || e.getClientRects().length) && getComputedStyle(e).visibility !== 'hidden' && !e.closest('.block, [hidden], details:not([open]) > :not(summary)');
  const all = [...document.querySelectorAll('#canvas input:not([type=hidden]), #canvas textarea, #canvas select, #canvas [contenteditable=true]')].filter(vis);
  const typed = all.filter((e) => !['radio', 'checkbox'].includes(e.type) && e.tagName !== 'SELECT').length;
  const radios = new Set(all.filter((e) => e.type === 'radio').map((e) => e.name)).size;
  const checks = all.filter((e) => e.type === 'checkbox').length;
  const selects = all.filter((e) => e.tagName === 'SELECT').length;
  const disclosed = [...document.querySelectorAll('#canvas details:not([open]) input, #canvas details:not([open]) textarea')].length;
  return {typed, radios, checks, selects, disclosed};
}"""


def here(page, name):
    expect(page.locator("#journey [aria-current=step]")).to_have_attribute("href", f"#{name}")


def test_a_course_from_nothing_to_published_in_five_steps(browser, server):  # noqa: F811
    author = Author(browser, server, "milestone").sign_in()
    page = author.page
    actions = 0
    started = time.monotonic()
    page.locator("#new-title").fill("دورة الخطوات الخمس")
    page.locator(".begin__go").click()
    actions += 2
    expect(page.locator("#journey li")).to_have_count(5)
    assert page.eval_on_selector_all("#journey a", "(links) => links.map((a) => a.getAttribute('href'))") == [f"#{s}" for s in STEPS]

    # A mistake on the way, and the way back: publishing too early lists what is left, each a link to its place.
    page.evaluate("location.hash = '#publish'")
    here(page, "publish")
    expect(page.get_by_role("button", name=re.compile("انشر الإصدار"))).to_have_count(0)
    page.locator(".todo a", has_text="الدورة بلا هدف مكتوب بعد").click()
    here(page, "about")

    # 1 The course: the goal is the only other thing it needs
    page.get_by_label("هدف الدورة").fill("أن يعرف الموظف ما يفعله في موقف تجريبي")
    actions += 1
    author.saved()
    expect(page.locator('#journey [data-step="about"]')).to_have_attribute("data-state", "done")
    page.locator("#onward .button").click()
    actions += 1

    # 2 The lessons: one lesson with a paragraph and a question
    here(page, "content")
    page.locator(".start__box").fill("الدرس الأول")
    page.locator(".start__go .button").click()
    actions += 2
    if not page.locator(".title-input").count():
        page.locator("#outline a", has_text="الدرس الأول").first.click()
        actions += 1
    expect(page.locator(".title-input")).to_have_value("الدرس الأول")
    author.add("نص")
    page.keyboard.type("نص تجريبي")
    question = author.add("سؤال")
    question.get_by_label("السؤال").fill("سؤال تجريبي")
    question.get_by_placeholder("الإجابة 1").fill("أولى")
    question.get_by_placeholder("الإجابة 2").fill("ثانية")
    question.locator(".option input[type=radio]").nth(1).check()
    actions += 7
    author.saved()

    # Leave, and come back to the draft where it was left
    address = page.url
    page.close()
    page = author.page = author.open()
    page.goto(f"{server}/studio/")
    expect(page.locator(".resume__row")).to_have_count(1)
    page.locator(".resume__row").click()
    expect(page.locator("#journey")).to_be_visible()
    page.goto(address)
    expect(page.locator(".title-input")).to_have_value("الدرس الأول")

    # 3 Completion and passing: one decision, the pass mark is already the Academy's own
    author.step("assess")
    actions += 1
    page.locator(".assess .purpose", has_text="تحسب درجة").click()
    actions += 1
    expect(page.get_by_label("درجة النجاح من 100")).to_have_value("75")
    author.saved()
    expect(page.locator('#journey [data-step="assess"]')).to_have_attribute("data-state", "done")

    # 4 Review and preview: a source, the course as an employee sees it, the six checks
    author.step("review")
    page.locator("#canvas li.is-missing .button").first.click()
    page.locator('.block[data-kind="sources"]').last.locator("input").nth(1).fill("مرجع تجريبي")
    actions += 3
    author.saved()
    author.step("review")
    actions += 1
    expect(page.frame_locator("#review-see iframe").locator(".learner")).to_be_visible()
    for check in page.locator('#canvas input[id^="check-"]').all():
        check.check()
        actions += 1
    author.saved()
    expect(page.locator('#journey [data-step="review"]')).to_have_attribute("data-state", "done")

    # 5 Publish and share
    author.step("publish")
    page.get_by_role("button", name="انشر الإصدار 1").click()
    actions += 2
    expect(page.locator(".sealed")).to_be_visible()
    seconds = round(time.monotonic() - started, 1)
    expect(page.locator('#journey [data-step="publish"]')).to_have_attribute("data-state", "done")
    expect(page.locator("#availability")).to_be_visible()  # who it reaches, optional, on the same step

    # Edit after publishing: the draft changes, version 1 stays as it was, and the change asks for the review again
    author.step("about")
    page.get_by_label("نبذة اختيارية عن الدورة").fill("نبذة أضيفت بعد النشر")
    author.saved()
    author.step("publish")
    expect(page.locator(".versions li")).to_have_count(1)
    expect(page.locator(".todo")).to_contain_text("لم تكتمل مراجعة الجودة")

    # What each step shows, on a computer and on a phone
    measured = {}
    for size in ({"width": 1440, "height": 900}, {"width": 390, "height": 844}, {"width": 320, "height": 720}):
        page.set_viewport_size(size)
        for name in STEPS:
            author.step(name)
            if name == "content":
                page.locator("#outline a", has_text="الدرس الأول").first.click()
            page.wait_for_timeout(250)
            no_sideways_scroll(page, f"step {name} at {size['width']}")
            if size["width"] == 1440:
                measured[name] = page.evaluate(COUNT)
            if size["width"] == 390:
                scan(page, f"step {name} on a phone")
    if os.environ.get("MEASURE_OUT"):
        with open(os.environ["MEASURE_OUT"], "w", encoding="utf-8") as out:
            json.dump({"steps": len(STEPS), "actions": actions, "seconds": seconds, "per_stage": measured}, out, ensure_ascii=False, indent=1)
    assert len(STEPS) == 5 and actions <= 30
    author.done()


def test_an_editor_who_may_not_publish_is_told_and_cannot(browser, server):  # noqa: F811
    course = manage_shell(server, """
import os
from django.contrib.auth.models import Group
from apps.accounts.models import User
from apps.courses import services
editor, made = User.objects.get_or_create(email="editor@example.test", defaults={"full_name": "Test Editor"})
editor.set_password(os.environ["STUDIO_E2E_PASSWORD"]); editor.save()
editor.groups.add(Group.objects.get(name="content_editor"))
course = services.create_course(editor, "دورة محرر تجريبية")
def do(op, **payload): return services.apply(editor, course.pk, op, payload)
do("course.update", revision=0, data={"title": "دورة محرر تجريبية", "goal": "هدف تجريبي", "language": "ar"})
lesson = do("lesson.add", title="درس تجريبي")["focus"]["id"]
for kind, data in (("text", {"html": "<p>نص تجريبي</p>"}), ("sources", {"items": [{"key": "s", "title": "مرجع تجريبي"}]})):
    pk = do("block.add", lesson=lesson, kind=kind)["focus"]["id"]; do("block.update", id=pk, revision=0, data=data)
do("review.confirm", keys=list(services.REVIEW_CHECKS))
print("E2E:" + str(course.pk))
""")
    editor = Author(browser, server, "editor").sign_in()
    page = editor.page
    page.goto(f"{server}/studio/courses/{course}/#publish")
    here(page, "publish")
    expect(page.locator(".panel")).to_contain_text("النشر ليس ضمن صلاحياتك")
    expect(page.get_by_role("button", name=re.compile("انشر الإصدار"))).to_have_count(0)
    editor.done()
