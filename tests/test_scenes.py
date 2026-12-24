"""Scenes, the visual and motion layer of the learning pages (docs/academy/visual/README.md). Off unless ACADEMY_SCENES,
so nothing changes on a page until it is switched on on purpose."""

import pytest

from apps.courses import covers

from .test_course_learning import Draft, Taker, _cache, author, learner  # noqa: F401  fixtures and helpers

pytestmark = pytest.mark.django_db


@pytest.fixture
def lesson_page(author, client, learner):
    d = Draft(author)
    d.publish()
    d.open()
    taker = Taker(client, learner, d)
    return lambda: taker.see(d.first)


def test_switched_off_the_pages_are_exactly_as_before(lesson_page, settings):
    settings.ACADEMY_SCENES = False
    page = lesson_page()
    assert "scenes.css" not in page and "scenes.js" not in page and "scenes-boot.js" not in page and "data-scenes" not in page


def test_switched_on_the_layer_is_loaded_and_marked(lesson_page, settings):
    settings.ACADEMY_SCENES = True
    page = lesson_page()
    assert "data-scenes" in page and "studio/scenes" in page and "scenes-boot" in page and "js/scenes" in page
    assert page.index("scenes-boot") < page.index("</head>")  # heard before the first frame (pagereveal)


def test_a_live_picture_states_its_progress_so_its_paint_can_move():
    svg = covers.svg(covers.NAMES[0], 0.25, live=True)
    assert 'data-progress="0.2500"' in svg
    assert "data-progress" not in covers.svg(covers.NAMES[0], 1)  # a still picture needs none
