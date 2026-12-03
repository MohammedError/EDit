"""Learning content, lesson flow and progress."""

import copy
import json

import pytest
from django.urls import reverse
from django.utils import translation

from apps.learning import content_loader
from apps.learning.models import Lesson, LessonProgress, Program

from .conftest import make_user

pytestmark = pytest.mark.django_db


@pytest.fixture
def program(db):
    directory = content_loader.CONTENT_ROOT / "general-awareness"
    return content_loader.load_program(directory, publish=True)


@pytest.fixture
def learner(db):
    return make_user("learner@example.com", full_name="Sample Learner", preferred_language="en")


@pytest.fixture
def learner_client(client, learner):
    client.force_login(learner)
    return client


# --- Content -------------------------------------------------------------------------------------

def test_all_shipped_content_is_valid():
    directories = content_loader.program_directories()
    assert directories
    for directory in directories:
        content_loader.read_program(directory)  # raises ContentError on any problem


def test_first_program_shape(program):
    modules = list(program.modules.order_by("order"))
    assert [m.key for m in modules] == ["cybersecurity", "privacy", "digital-literacy", "workplace-behaviour"]
    assert all(m.lessons.count() == 3 for m in modules)
    for lesson in Lesson.objects.all():
        assert 5 <= lesson.minutes <= 7
        assert all(s["url"].startswith("https://") for s in lesson.sources)


def test_loader_is_idempotent(program):
    content_loader.load_program(content_loader.CONTENT_ROOT / "general-awareness")
    assert Program.objects.count() == 1
    assert Lesson.objects.count() == 12
    assert Program.objects.get().is_published is True  # publish=None keeps the existing flag


def _sample_lesson():
    path = content_loader.CONTENT_ROOT / "general-awareness" / "lessons" / "01-phishing.json"
    return json.loads(path.read_text(encoding="utf-8"))


def test_validator_rejects_mismatched_answers():
    data = _sample_lesson()
    data["en"]["check"]["answer"] = (data["ar"]["check"]["answer"] + 1) % len(data["en"]["check"]["options"])
    assert any("equivalent" in e for e in content_loader.validate_lesson(data, "x"))


@pytest.mark.parametrize(
    "mutate",
    [
        lambda d: d.update(sources=[]),
        lambda d: d["sources"].append({"publisher": "X", "title": "Y", "url": "http://insecure.example.org"}),
        lambda d: d.update(minutes=25),
        lambda d: d["ar"].pop("summary"),
        lambda d: d["en"]["check"].update(answer=9),
    ],
)
def test_validator_rejects_bad_lessons(mutate):
    data = copy.deepcopy(_sample_lesson())
    mutate(data)
    assert content_loader.validate_lesson(data, "x")


# --- Access --------------------------------------------------------------------------------------

def test_lesson_requires_sign_in(client, program):
    lesson = program.lessons().first()
    response = client.get(reverse("learning:lesson", args=[program.slug, lesson.slug]))
    assert response.status_code == 302
    assert reverse("sign_in") in response["Location"]


def test_unpublished_program_hidden_from_employees(learner_client, program):
    Program.objects.update(is_published=False)
    assert learner_client.get(reverse("learning:program", args=[program.slug])).status_code == 404


def test_unpublished_program_visible_to_admins_for_review(admin_client, program):
    Program.objects.update(is_published=False)
    assert admin_client.get(reverse("learning:program", args=[program.slug])).status_code == 200


# --- Lesson flow ---------------------------------------------------------------------------------

def test_lesson_renders_in_users_language_with_contact(learner_client, program, settings):
    settings.ACADEMY_REPORT_CONTACT_EN = "the IT help desk"
    lesson = program.lessons().first()
    response = learner_client.get(reverse("learning:lesson", args=[program.slug, lesson.slug]))
    assert response.status_code == 200
    html = response.content.decode()
    assert lesson.content_en["title"] in html
    assert "{{report_contact}}" not in html
    assert "<strong>" in html  # **bold** markup rendered


def test_lesson_text_escapes_html():
    from apps.learning.templatetags.learning import lesson_text

    assert "<script>" not in lesson_text("<script>alert(1)</script> **ok**")
    assert "<strong>ok</strong>" in lesson_text("<script>alert(1)</script> **ok**")


def test_answering_completes_lesson_and_shows_feedback(learner_client, learner, program):
    lesson = program.lessons().first()
    url = reverse("learning:lesson", args=[program.slug, lesson.slug])
    answer = lesson.content_en["check"]["answer"]
    wrong = (answer + 1) % len(lesson.content_en["check"]["options"])

    response = learner_client.post(reverse("learning:lesson_answer", args=[program.slug, lesson.slug]), {"choice": wrong})
    assert response["Location"].endswith("#check")
    page = learner_client.get(url)
    assert page.context["answered"] == wrong and page.context["correct"] is False
    progress = LessonProgress.objects.get(user=learner, lesson=lesson)
    assert progress.completed_at is not None and progress.check_correct is False

    learner_client.post(reverse("learning:lesson_retry", args=[program.slug, lesson.slug]))
    learner_client.post(reverse("learning:lesson_answer", args=[program.slug, lesson.slug]), {"choice": answer})
    page = learner_client.get(url)
    assert page.context["correct"] is True
    progress.refresh_from_db()
    assert progress.check_attempts == 2 and progress.check_correct is True


@pytest.mark.parametrize("choice", ["", "abc", "-1", "99"])
def test_invalid_answers_are_rejected(learner_client, learner, program, choice):
    lesson = program.lessons().first()
    learner_client.post(reverse("learning:lesson_answer", args=[program.slug, lesson.slug]), {"choice": choice})
    assert not LessonProgress.objects.filter(user=learner, lesson=lesson, completed_at__isnull=False).exists()


def test_answer_requires_post(learner_client, program):
    lesson = program.lessons().first()
    assert learner_client.get(reverse("learning:lesson_answer", args=[program.slug, lesson.slug])).status_code == 405


def test_progress_counts(learner, program):
    from apps.learning import progress as prog

    lessons = list(program.lessons())
    for lesson in lessons[:3]:
        prog.record_check_answer(learner, lesson, 0)
    p = prog.program_progress(learner, program)
    assert (p.done, p.total, p.percent) == (3, 12, 25)
    assert p.next_lesson == lessons[3]


def test_home_and_progress_pages(learner_client, program):
    home = learner_client.get(reverse("home"))
    assert home.status_code == 200
    assert program.title_en in home.content.decode()
    assert learner_client.get(reverse("learning:progress")).status_code == 200
    assert learner_client.get(reverse("learning:settings")).status_code == 200


def test_arabic_lesson_page(client, program):
    user = make_user("arabic.learner@example.com", preferred_language="ar")
    client.force_login(user)
    lesson = program.lessons().first()
    with translation.override("ar"):
        response = client.get(reverse("learning:lesson", args=[program.slug, lesson.slug]), HTTP_ACCEPT_LANGUAGE="ar")
    html = response.content.decode()
    assert 'dir="rtl"' in html
    assert lesson.content_ar["title"] in html


# --- Campaign link -------------------------------------------------------------------------------

def test_invitation_links_to_program(program, settings):
    from apps.campaigns.models import Campaign
    from apps.campaigns.rendering import campaign_link

    settings.SITE_URL = "https://academy.example.com"
    campaign = Campaign(name="Invite", kind="invitation", program=program)
    assert campaign_link(campaign) == "https://academy.example.com" + reverse("learning:program", args=[program.slug])
