"""The branching scenario experience (docs/academy/experience-research.md): scenes and choices that lead from one to
another until an outcome, authored in the Studio, played on the lesson page. Presentation and practice only: nothing is
stored and nothing counts toward progress or scores. The words below are placeholders made up for the test."""

import importlib.util
import re
from pathlib import Path

from django.template.loader import render_to_string

from apps.courses import blocks, language
from apps.courses.strings import strings


def complete():
    return {
        "scenes": [{"key": "start", "text": "A placeholder situation"}, {"key": "next", "text": "A second placeholder moment"},
                   {"key": "good", "text": "It went well", "ending": "good"}, {"key": "poor", "text": "It went badly", "ending": "poor"}],
        "choices": [
            {"key": "a", "scene": "start", "text": "First choice", "feedback": "What follows the first", "to": "next"},
            {"key": "b", "scene": "start", "text": "Second choice", "feedback": "What follows the second", "to": "poor"},
            {"key": "c", "scene": "next", "text": "Third choice", "feedback": "What follows the third", "to": "good"},
            {"key": "d", "scene": "next", "text": "Fourth choice", "feedback": "What follows the fourth", "to": "poor"},
        ],
    }


def test_a_complete_scenario_is_kept_as_written_and_can_be_published():
    data = blocks.clean_data("scenario", complete())
    assert [s["key"] for s in data["scenes"]] == ["start", "next", "good", "poor"]
    assert [(c["scene"], c["to"]) for c in data["choices"]] == [("start", "next"), ("start", "poor"), ("next", "good"), ("next", "poor")]
    assert blocks.problems("scenario", data, {}) == []


def test_links_to_scenes_that_are_gone_are_emptied_and_orphan_choices_dropped():
    raw = complete()
    raw["choices"].append({"key": "e", "scene": "gone", "text": "Orphan", "feedback": "x", "to": "start"})
    raw["choices"][0]["to"] = "nowhere"
    raw["scenes"][2]["ending"] = "maybe"  # not an ending kind: a decision scene
    data = blocks.clean_data("scenario", raw)
    assert "e" not in [c["key"] for c in data["choices"]] and data["choices"][0]["to"] == ""
    assert data["scenes"][2]["ending"] == ""
    assert "scenario_links" in blocks.problems("scenario", data, {})


def test_what_keeps_a_scenario_from_being_played_through_is_named():
    def problems(change):
        raw = complete()
        change(raw)
        return blocks.problems("scenario", blocks.clean_data("scenario", raw), {})
    assert "scenario_empty" in problems(lambda r: r["scenes"][1].update(text=" "))
    assert "scenario_choices" in problems(lambda r: r["choices"].pop(3))
    assert "scenario_choices" in problems(lambda r: r["choices"][0].update(feedback=""))
    assert "scenario_links" in problems(lambda r: r["choices"][2].update(to="next"))  # back to its own scene
    assert "scenario_unreachable" in problems(lambda r: r["scenes"].append({"key": "lost", "text": "Nobody gets here", "ending": "poor"}))
    assert "scenario_ending" in problems(lambda r: r["scenes"][2].update(ending="poor"))
    assert blocks.problems("scenario", blocks.clean_data("scenario", {}), {}) == ["scenario_empty"]


def test_a_new_scenario_starts_with_one_decision_and_two_outcomes():
    data = blocks.default_data("scenario")
    assert [s["ending"] for s in data["scenes"]] == ["", "good", "poor"] and len(data["choices"]) == 2
    assert set(blocks.problems("scenario", data, {})) == {"scenario_empty", "scenario_choices"}  # only the words are missing


def test_every_language_shares_the_structure_and_keeps_its_own_words():
    data = blocks.clean_data("scenario", complete())
    words = language.words_of("scenario", data)
    assert words["scenes"]["start"] == {"text": "A placeholder situation"}
    assert words["choices"]["a"] == {"text": "First choice", "feedback": "What follows the first"}
    seen = language.view("scenario", data, {"scenes": {"start": {"text": "Arabic words"}}, "choices": {}})
    assert seen["scenes"][0]["text"] == "Arabic words" and seen["choices"][0]["to"] == "next"  # links are structure


def test_without_script_the_whole_scenario_is_readable_in_order():
    data = blocks.clean_data("scenario", complete())
    t = strings("en")
    page = render_to_string("courses/learner/scenario.html", {"block": {"id": "b1", "kind": "scenario", "data": data}, "t": t})
    for scene in data["scenes"]:
        assert scene["text"] in page
    for choice in data["choices"]:
        assert choice["text"] in page and choice["feedback"] in page and f'data-to="{choice["to"]}"' in page
    assert t["l_scenario_good"] in page and t["l_scenario_poor"] in page and 'style="' not in page


def test_the_course_lint_reads_only_the_words_a_reader_sees():
    spec = importlib.util.spec_from_file_location("lint", Path(__file__).resolve().parent.parent / "docs/academy/programs/lint.py")
    lint = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(lint)
    data = blocks.clean_data("scenario", complete())
    texts = lint.visible_texts({"kind": "scenario", "en": data}, "en")
    flat = " ".join(t if isinstance(t, str) else " ".join(map(str, t)) for t in texts)
    assert "A placeholder situation" in flat and "What follows the fourth" in flat
    assert not re.search(r"\b(start|next|good|poor)\b", flat.replace("It went well", "").replace("It went badly", "")), flat


def test_the_scenario_words_exist_in_both_languages_without_punctuation():
    keys = ["kind_scenario", "scenario_scene_n", "scenario_add_scene", "scenario_text", "scenario_kind", "scenario_kind_decide",
            "scenario_kind_good", "scenario_kind_poor", "scenario_choice_n", "scenario_add_choice", "scenario_choice_text",
            "scenario_feedback", "scenario_to", "scenario_to_none", "scenario_start", "l_scenario", "l_scenario_hint",
            "l_scenario_continue", "l_scenario_again", "l_scenario_good", "l_scenario_poor", "l_scenario_path", "l_scenario_step",
            "issue_scenario_empty", "issue_scenario_choices", "issue_scenario_links", "issue_scenario_unreachable", "issue_scenario_ending"]
    for code in ("ar", "en"):
        t = strings(code)
        for key in keys:
            assert t[key] and not re.search(r"[.,;:!?،؛؟'\"()\-]", t[key].replace("{n}", "")), (code, key)
