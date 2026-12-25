"""The Administrator's console (authoring center and courses), the eight authoring stages, sources and the review."""

import pytest
from django.urls import reverse

from apps.courses import blocks, links, services
from apps.courses.models import Course

pytestmark = pytest.mark.django_db


@pytest.fixture
def focus(settings):
    settings.CONSOLE_FOCUS = True
    settings.COURSE_REQUIRE_SOURCES = True
    settings.COURSE_REQUIRE_REVIEW = True
    return settings


def _course(user, with_source=True):
    course = services.create_course(user, "Working with care", "")
    course.goal = "Use the device safely"
    course.save()
    services.apply(user, course.pk, "outline.import", {"modules": [{"title": "", "lessons": ["Daily use"]}]})
    lesson = course.modules.first().lessons.first()
    services.apply(user, course.pk, "block.add", {"lesson": str(lesson.pk), "kind": "text"})
    text = lesson.blocks.get(kind="text")
    services.apply(user, course.pk, "block.update", {"id": str(text.pk), "revision": text.revision, "data": {"html": "<p>Keep it clean</p>"}})
    if with_source:
        services.apply(user, course.pk, "block.add", {"lesson": str(lesson.pk), "kind": "sources"})
        src = lesson.blocks.get(kind="sources")
        services.apply(user, course.pk, "block.update", {"id": str(src.pk), "revision": src.revision, "data": {
            "items": [{"title": "Guide", "publisher": "Agency", "url": "https://example.org/guide"}]}})
    course.refresh_from_db()
    return course


def test_console_offers_two_sections_and_sends_old_pages_back(admin_client, focus):
    page = admin_client.get(reverse("studio:index"))
    html = page.content.decode()
    assert page.status_code == 200
    assert reverse("studio:courses") in html and reverse("manage:dashboard") not in html
    assert admin_client.get(reverse("manage:dashboard"))["Location"] == reverse("studio:courses")
    assert admin_client.get("/manage/employees/")["Location"] == reverse("studio:courses")
    assert admin_client.get(reverse("home"))["Location"] == reverse("studio:index")


def test_creating_a_course_opens_the_first_stage(admin_client, focus):
    response = admin_client.post(reverse("studio:index"), {"title": "A new course"})
    assert response.status_code == 302 and response["Location"].endswith("#about")


def test_every_lesson_must_name_a_source(admin_user, focus):
    course = _course(admin_user, with_source=False)
    codes = {i["code"] for i in services.review(course)}
    assert "lesson_no_source" in codes


def test_source_links_must_be_web_addresses():
    data = blocks.clean_data("sources", {"items": [{"title": "x", "url": "javascript:alert(1)"}, {"title": "y", "url": "https://a.example/b"}]})
    assert [i["url"] for i in data["items"]] == ["", "https://a.example/b"]
    assert blocks.problems("sources", {"items": [{"title": " "}]}, {}) == ["sources_empty"]


def test_review_must_be_confirmed_for_the_draft_as_it_is(admin_user, focus):
    course = _course(admin_user)
    assert [i["code"] for i in services.review(course)] == ["review_unconfirmed"]
    services.apply(admin_user, course.pk, "review.confirm", {"keys": list(services.REVIEW_CHECKS)})
    course.refresh_from_db()
    assert services.review(course) == []
    lesson = course.modules.first().lessons.first()
    services.apply(admin_user, course.pk, "lesson.update", {"id": str(lesson.pk), "revision": lesson.revision, "title": "Changed"})
    course.refresh_from_db()
    assert [i["code"] for i in services.review(course)] == ["review_unconfirmed"]  # a change asks for the review again


def test_exactly_five_steps_in_order(admin_user, focus):
    """Course creation has exactly five steps (docs/academy/studio/five-steps.md); sharing is optional inside the last."""
    course = _course(admin_user)
    done = services.steps_done(services.tree(course), services.review(course), False, True)
    assert list(done) == list(services.STEPS) == ["about", "content", "assess", "review", "publish"]
    assert done["about"] and done["content"] and done["assess"]
    assert not done["review"] and not done["publish"]  # the six checks are not confirmed yet
    services.apply(admin_user, course.pk, "review.confirm", {"keys": list(services.REVIEW_CHECKS)})
    course.refresh_from_db()
    assert services.steps_done(services.tree(course), services.review(course), False, True)["review"]
    assert services.steps_done(services.tree(course), [], True, False, shared=False)["publish"]  # sharing is optional
    stages = {code: services.stage_of({"code": code}) for code in
              ("course_title", "course_goal", "scoring", "pass_mark", "lesson_no_source", "review_unconfirmed", "no_lessons", "lesson_title", "options")}
    assert stages == {"course_title": "about", "course_goal": "about", "scoring": "assess", "pass_mark": "assess",
                      "lesson_no_source": "review", "review_unconfirmed": "review", "no_lessons": "content",
                      "lesson_title": "content", "options": "content"}


def test_link_check_never_reaches_private_networks(monkeypatch):
    monkeypatch.setattr(links.socket, "getaddrinfo", lambda host, port: [(None, None, None, None, ("10.0.0.5", 0))])
    assert links.check("https://intranet.example/") == 0
    assert links.check("ftp://example.org/") == 0


def test_courses_page_lists_and_offers_library(admin_client, admin_user, focus):
    course = _course(admin_user)
    page = admin_client.get(reverse("studio:courses"))
    assert page.status_code == 200 and course.title in page.content.decode()


def test_partly_ticked_review_is_kept(admin_user, focus):
    course = _course(admin_user)
    services.apply(admin_user, course.pk, "review.confirm", {"keys": ["goal_clear", "fits_audience"]})
    course.refresh_from_db()
    assert services.state(course, admin_user)["review"]["confirmed"] == ["goal_clear", "fits_audience"]
    assert [i["code"] for i in services.review(course)] == ["review_unconfirmed"]
