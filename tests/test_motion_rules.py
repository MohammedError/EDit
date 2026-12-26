"""The motion and visual rules of the employee pages after the creative refoundation
(docs/academy/refoundation/creative-direction.md, section 5 and section 11): the old scenes layer is retired, every
animation stops under reduced motion (the system setting or the account's), keyframes move only what the compositor
can move plus the two named exceptions, and nothing needs a style attribute, which the content security policy refuses."""

import re
from pathlib import Path

import pytest

from apps.courses import covers

from .test_course_learning import Draft, Taker, _cache, author, learner  # noqa: F401  fixtures and helpers

pytestmark = pytest.mark.django_db
STUDIO = Path(__file__).resolve().parent.parent / "static" / "studio"
SHEETS = ["tokens.css", "learn.css", "experience.css", "channels.css"]
# What a keyframe may change: the compositor's three, plus the ring of completion closing (stroke-dashoffset) and the
# painted cue filling from where its sentence starts (background-size), both named moments of the direction.
MOVABLE = {"transform", "opacity", "clip-path", "stroke-dashoffset", "background-size", "--sweep", "outline-offset"}


@pytest.fixture
def lesson_page(author, client, learner):
    d = Draft(author)
    d.publish()
    d.open()
    taker = Taker(client, learner, d)
    return lambda: taker.see(d.first)


def test_the_old_scenes_layer_is_retired(lesson_page):
    page = lesson_page()
    assert "data-scenes" not in page and "scenes.css" not in page and "scenes.js" not in page
    assert not (STUDIO / "scenes.css").exists() and not (STUDIO / "js" / "scenes.js").exists()


def test_the_lesson_page_loads_the_new_system(lesson_page):
    page = lesson_page()
    assert "studio/tokens.css" in page and "studio/learn.css" in page and "studio/learner.css" not in page


def test_a_live_picture_states_its_exact_progress_so_its_paint_can_move():
    svg = covers.svg(covers.NAMES[0], 1 / 3, live=True)
    assert f'data-progress="{1 / 3!r}"' in svg  # exact, so learner.js compares equal values as equal
    assert "data-progress" not in covers.svg(covers.NAMES[0], 1)  # a still picture needs none


def test_reduced_motion_stops_every_animation_in_one_place():
    css = (STUDIO / "tokens.css").read_text(encoding="utf-8")
    reduce = css.split("@media (prefers-reduced-motion: reduce)", 1)[1].split("\n}\n", 1)[0]
    assert "animation-duration: 0s !important" in reduce and "transition-duration: 0s !important" in reduce
    account = css.split('html[data-motion="less"] *,', 1)[1].split("}", 1)[0]
    assert "animation-duration: 0s !important" in account


@pytest.mark.parametrize("name", SHEETS)
def test_every_keyframe_moves_only_what_may_move(name):
    css = re.sub(r"/\*.*?\*/", "", (STUDIO / name).read_text(encoding="utf-8"), flags=re.S)
    for frames, body in re.findall(r"@keyframes\s+([\w-]+)\s*\{((?:[^{}]*\{[^{}]*\})*)\s*\}", css):
        properties = set(re.findall(r"([a-z-]+)\s*:", body))
        assert properties <= MOVABLE, f"{name} {frames} moves {properties - MOVABLE}"


def test_the_lesson_bar_holds_where_the_learner_is(lesson_page):
    """The course line and the track share one bar, kept in sight while the lesson is read."""
    page = lesson_page()
    bar = page.split('class="lesson-bar"', 1)[1].split('<div class="plate">', 1)[0]
    assert 'class="course-line"' in bar and 'class="track"' in bar and 'class="is-here"' in bar


def test_the_title_is_inside_the_main_landmark(lesson_page):
    """The skip link lands on the lesson, title first; no second banner beside the bar."""
    page = lesson_page()
    main = page.split('<main class="lesson" id="main">', 1)[1]
    assert 'class="plate__title"' in main.split("</main>", 1)[0]
    assert page.count("<main") == 1


def test_the_lesson_pages_need_no_style_attribute(lesson_page):
    assert 'style="' not in lesson_page()
