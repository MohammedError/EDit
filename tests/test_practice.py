"""Practising a procedure (docs/academy/experience-research.md): under numbered steps the learner can put them back in
order from memory. Presentation only: it changes nothing that was read or asked, nothing is stored, and it counts
toward nothing."""

from django.template.loader import render_to_string

from apps.courses import blocks, learning
from apps.courses.strings import strings


def _steps(n, **extra):
    return {"id": "b1", "kind": "steps", "data": {"items": [{"key": f"k{i}", "text": f"Step text {i}"} for i in range(n)], **extra}}


def test_practice_is_on_unless_the_author_turns_it_off_and_only_off_is_stored():
    on = blocks.clean_data("steps", {"items": [{"text": "a"}, {"text": "b"}, {"text": "c"}]})
    assert "practice" not in on
    assert "practice" not in blocks.clean_data("steps", {"items": [{"text": "a"}], "practice": True})
    assert blocks.clean_data("steps", {"items": [{"text": "a"}], "practice": False})["practice"] is False


def test_switching_practice_keeps_every_learners_work():
    """Not part of what was read: a lesson's fingerprint is the same with practice on or off."""
    on, off = _steps(3), _steps(3, practice=False)
    assert learning.block_print(on) == learning.block_print(off)
    assert learning.lesson_print({"blocks": [on]}) == learning.lesson_print({"blocks": [off]})


def test_the_lesson_offers_practice_from_three_steps_and_only_when_on():
    t = strings("en")
    three = render_to_string("courses/learner/steps.html", {"block": _steps(3), "t": t})
    assert 'class="practice"' in three and " hidden>" in three  # shown by the script, so without it nothing is offered
    assert t["l_practice"] in three and f'data-some="{t["l_practice_some"]}"' in three
    assert 'class="practice"' not in render_to_string("courses/learner/steps.html", {"block": _steps(2), "t": t})
    assert 'class="practice"' not in render_to_string("courses/learner/steps.html", {"block": _steps(4, practice=False), "t": t})
    assert '<ol class="steps">' in three  # the steps themselves are unchanged


def test_the_practice_words_exist_in_both_languages_without_punctuation():
    import re

    for language in ("ar", "en"):
        t = strings(language)
        for key in ("steps_practice", "l_practice", "l_practice_hint", "l_practice_check", "l_practice_undo", "l_practice_again",
                    "l_practice_placed", "l_practice_all", "l_practice_some", "l_practice_order"):
            assert t[key] and not re.search(r"[.,;:!?،؛؟'\"()\-]", t[key].replace("{n}", "").replace("{total}", "")), (language, key)
