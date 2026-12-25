"""Scenes, the visual and motion layer of the learning pages (docs/academy/visual/README.md), and the new experience
pages (docs/academy/experience/decisions.md). Scenes is off unless ACADEMY_SCENES, so nothing changes on a lesson page
until it is switched on on purpose."""

import re
from pathlib import Path

import pytest

from apps.courses import covers

from .test_course_learning import Draft, Taker, _cache, author, learner  # noqa: F401  fixtures and helpers

pytestmark = pytest.mark.django_db
STUDIO = Path(__file__).resolve().parent.parent / "static" / "studio"
MOTION_FILES = ["scenes.css", "journey.css", "welcome.css"]


@pytest.fixture
def lesson_page(author, client, learner):
    d = Draft(author)
    d.publish()
    d.open()
    taker = Taker(client, learner, d)
    return lambda: taker.see(d.first)


def test_switched_off_the_lesson_pages_are_exactly_as_before(lesson_page, settings):
    settings.ACADEMY_SCENES = False
    page = lesson_page()
    assert "scenes.css" not in page and "scenes.js" not in page and "data-scenes" not in page


def test_switched_on_the_layer_is_loaded_and_marked(lesson_page, settings):
    settings.ACADEMY_SCENES = True
    page = lesson_page()
    assert "data-scenes" in page and "studio/scenes.css" in page and "js/scenes.js" in page


def test_a_live_picture_states_its_exact_progress_so_its_paint_can_move():
    svg = covers.svg(covers.NAMES[0], 1 / 3, live=True)
    assert f'data-progress="{1 / 3!r}"' in svg  # exact, so learner.js compares equal values as equal
    assert "data-progress" not in covers.svg(covers.NAMES[0], 1)  # a still picture needs none


@pytest.mark.parametrize("name", MOTION_FILES)
def test_every_animation_waits_for_motion_to_be_welcome(name):
    """Rule 5 of the README: with reduced motion (system or account) nothing travels."""
    css = re.sub(r"/\*.*?\*/", "", (STUDIO / name).read_text(encoding="utf-8"), flags=re.S)
    welcome = css.split("@media (prefers-reduced-motion: no-preference)")
    outside = welcome[0] + "".join(part.split("\n}\n", 1)[1] if "\n}\n" in part else "" for part in welcome[1:])
    assert not re.search(r"\banimation(-name)?\s*:", outside), f"{name}: an animation outside the no-preference block"
    for block in welcome[1:]:
        for rule in re.findall(r"([^{}]+)\{[^{}]*animation\s*:", block):
            assert 'data-motion="less"' in rule, f"{name}: {rule.strip()} ignores the account setting"


def test_scenes_names_no_view_transition_of_its_own():
    """The frame names were removed after review: the old page is usually scrolled, so they moved most."""
    assert "view-transition-name" not in (STUDIO / "scenes.css").read_text(encoding="utf-8")


def test_the_lesson_bar_holds_where_the_learner_is(lesson_page, settings):
    """The course line and the track share one bar, which scenes.css keeps in sight while the lesson is read."""
    settings.ACADEMY_SCENES = True
    page = lesson_page()
    bar = page.split('class="lesson-bar"', 1)[1].split('<div class="lesson-title">', 1)[0]
    assert 'class="course-line"' in bar and 'class="track"' in bar and 'class="is-here"' in bar


def test_the_welcome_needs_no_style_attribute(client, db):
    """The content security policy refuses style attributes (style-src 'self'): the tiles' order lives in welcome.css."""
    page = client.get("/").content.decode()
    assert "welcome-arch__tile" in page and 'style="' not in page
    css = (STUDIO / "welcome.css").read_text(encoding="utf-8")
    assert ".welcome-arch__tile:nth-child(2) { --i: 1; }" in css


def test_every_move_of_the_lesson_uses_only_what_the_compositor_can_move():
    """Rule 2 of the motion language: keyframes change only transform, opacity and clip-path."""
    css = re.sub(r"/\*.*?\*/", "", (STUDIO / "scenes.css").read_text(encoding="utf-8"), flags=re.S)
    found = re.findall(r"@keyframes\s+([\w-]+)\s*\{((?:[^{}]*\{[^{}]*\})*)\s*\}", css)
    assert len(found) >= 9  # every move of the language is read, not none
    for name, body in found:
        properties = set(re.findall(r"([a-z-]+)\s*:", body))
        assert properties <= {"transform", "opacity", "clip-path"}, f"{name} moves {properties}"
