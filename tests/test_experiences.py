"""Designed experiences over a lesson's own content (apps/courses/experiences.py, docs/academy/experience/verification-lab.md).
The words below are placeholders made up for the test; the real lesson is only named by its key."""

import importlib

import pytest
from django.apps import apps as django_apps

from apps.courses import experiences, services
from apps.courses.models import CourseVersion, LessonExperience
from apps.courses.strings import strings

from .test_course_learning import _cache, author  # noqa: F401  fixtures

pytestmark = pytest.mark.django_db
MIGRATION = importlib.import_module("apps.courses.migrations.0015_channel_map_for_verification")


def question(key, routes):
    return {"id": key, "kind": "question", "data": {"situation": "A placeholder situation", "prompt": "A placeholder question",
                                                     "options": [{"key": k, "text": k} for k in routes]}}


def shaped(lesson_id="lesson-1"):
    """A lesson with the shape the channel map was designed for."""
    return {"id": lesson_id, "blocks": [
        question("q1", ["o0", "o1", "o2"]), {"id": "n1", "kind": "notice", "data": {}}, {"id": "n2", "kind": "notice", "data": {}},
        {"id": "s1", "kind": "steps", "data": {}}, question("q2", ["o0", "o1", "o2"]), {"id": "n3", "kind": "notice", "data": {}},
        {"id": "r1", "kind": "sources", "data": {}}]}


PARTY = {"ar": "الطرف", "en": "the party"}


def config():
    return {"scenes": [
        {"type": "message", "block": "q1", "real": PARTY, "routes": {"o2": "known", "o1": "same", "o0": "same"}},
        {"type": "compare", "blocks": ["n1", "n2"], "real": PARTY},
        {"type": "message", "block": "q2", "real": PARTY, "routes": {"o2": "known", "o1": "same", "o0": "act"}},
        {"type": "rule", "block": "n3", "real": PARTY},
    ]}


def test_a_configuration_that_fits_the_lesson_has_no_problem():
    assert experiences.channels_problems(config(), shaped()) == []


def test_a_configuration_that_no_longer_fits_is_named_and_never_shown():
    def problems(change):
        made = config()
        change(made)
        return experiences.channels_problems(made, shaped())
    assert "message_block" in problems(lambda c: c["scenes"][0].update(block="n1"))
    assert "message_routes" in problems(lambda c: c["scenes"][0]["routes"].pop("o0"))
    assert "message_routes" in problems(lambda c: c["scenes"][2]["routes"].update(o0="teleport"))
    assert "compare_blocks" in problems(lambda c: c["scenes"][1].update(blocks=["n1", "s1"]))
    assert "rule_block" in problems(lambda c: c["scenes"][3].update(block="q1"))
    assert "real_party" in problems(lambda c: c["scenes"][1].update(real={"ar": "الطرف"}))
    assert "scene_type" in problems(lambda c: c["scenes"].append({"type": "fireworks"}))
    assert experiences.channels_problems({}, shaped()) == ["no_scenes"]


def test_the_page_gets_the_experience_in_the_language_it_is_read_in(db):
    LessonExperience.objects.create(lesson_id="lesson-1", kind="channels", config=config())
    seen = experiences.for_lesson(shaped(), "en", strings("en"))
    assert seen["kind"] == "channels" and [s["type"] for s in seen["scenes"]] == ["message", "compare", "message", "rule"]
    assert seen["scenes"][0]["real"] == "the party" and seen["words"]["you"] == strings("en")["x_you"]
    assert experiences.for_lesson(shaped(), "ar", strings("ar"))["scenes"][1]["real"] == "الطرف"
    assert experiences.for_lesson(shaped("another"), "en", strings("en")) is None  # nothing designed for it
    LessonExperience.objects.update(active=False)
    assert experiences.for_lesson(shaped(), "en", strings("en")) is None
    LessonExperience.objects.update(active=True)
    changed = shaped()
    changed["blocks"][1]["kind"] = "text"  # a later version changed the lesson: it shows as usual
    assert experiences.for_lesson(changed, "en", strings("en")) is None


def test_the_migration_attaches_the_map_only_to_the_lesson_it_was_designed_for(author):  # noqa: F811
    course = services.create_course(author, "Placeholder course")
    def version(lesson, number):
        return CourseVersion.objects.create(course_id=course.pk, number=number, published_by=author,
                                            snapshot={"modules": [{"lessons": [lesson]}]})
    wrong = shaped(MIGRATION.LESSON)
    wrong["blocks"].pop(3)  # not the shape it was designed for
    version(wrong, 1)
    MIGRATION.attach(django_apps, None)
    assert not LessonExperience.objects.exists()
    right = shaped(MIGRATION.LESSON)
    version(right, 2)
    MIGRATION.attach(django_apps, None)
    row = LessonExperience.objects.get(lesson_id=MIGRATION.LESSON)
    assert experiences.channels_problems(row.config, right) == []
    assert row.config["scenes"][0]["real"]["en"] == "the supplier" and row.config["scenes"][2]["routes"]["o0"] == "act"
    MIGRATION.detach(django_apps, None)
    assert not LessonExperience.objects.exists()


def test_the_words_of_the_map_exist_in_both_languages_without_punctuation():
    import re

    for code in ("ar", "en"):
        t = strings(code)
        for key in ("map", "you", "channel_message", "channel_known", "faker", "arrives", "compare_hint"):
            assert t[f"x_{key}"] and not re.search(r"[.,;:!?،؛؟'\"()\-]", t[f"x_{key}"]), (code, key)
