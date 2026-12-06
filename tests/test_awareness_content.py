"""Awareness content, input validation and certificate IDs."""

import copy
import re

import pytest

from apps.awareness import content
from apps.awareness.models import CROCKFORD, new_public_id, normalise_public_id, public_id_candidates
from apps.awareness.validators import InvalidInput, clean_email, clean_name, name_needs_review, names_match


def _shipped():
    return content._read(content.EXPERIENCE_FILE), content._read(content.SOURCES_FILE)


def test_shipped_content_is_valid():
    data, sources = _shipped()
    assert content.validate(data, sources) == []
    assert 4 <= len(data["scenes"]) <= 5
    assert 3 <= len(data["questions"]) <= 5
    assert data["pass_mark"] <= len(data["questions"])


def test_every_scene_cites_a_registered_source():
    data, sources = _shipped()
    ids = {s["id"] for s in sources["sources"]}
    for scene in data["scenes"]:
        assert scene["sources"] and set(scene["sources"]) <= ids


def test_public_bundle_never_contains_the_answer_key():
    bundle = content.public_bundle()
    for item in bundle["questions"]:
        assert "answer" not in item
        assert "explain" not in item["ar"] and "explain" not in item["en"]
    assert "hash" not in bundle
    demo = content.public_bundle(include_answers=True)
    assert all("answer" in item for item in demo["questions"])
    # The cached content itself is untouched.
    assert all("answer" in item for item in content.load()["questions"])


@pytest.mark.parametrize("breakage, expected", [
    (lambda d: d["questions"][0].update(answer="nope"), "the answer must be one of the options"),
    (lambda d: d["scenes"][0]["en"].update(headline="x" * 91), "max 90"),
    (lambda d: d["scenes"][0]["ar"]["body"].append("نص {phone_number}"), "unknown placeholder"),
    (lambda d: d["scenes"][0].update(sources=["made-up"]), "unknown sources"),
    (lambda d: d["scenes"].pop(), None),  # 5 -> 4 scenes is still valid
    (lambda d: d["questions"].extend(copy.deepcopy(d["questions"][:1])), "question keys must be unique"),
])
def test_validation_catches_problems(breakage, expected):
    data, sources = _shipped()
    data = copy.deepcopy(data)
    breakage(data)
    errors = content.validate(data, sources)
    if expected is None:
        # Dropping a scene orphans the questions that point at it; nothing else should fail.
        assert all("unknown scene" in e for e in errors)
    else:
        assert any(expected in e for e in errors), errors


def test_interactions_must_match_between_languages():
    data, sources = _shipped()
    data = copy.deepcopy(data)
    scene = next(s for s in data["scenes"] if s["ar"].get("interaction"))
    scene["ar"]["interaction"] = copy.deepcopy(scene["ar"]["interaction"])
    items = scene["ar"]["interaction"].get("items") or scene["ar"]["interaction"].get("options")
    items[0]["key"] = "renamed-key"
    errors = content.validate(data, sources)
    assert any("interactions must match" in e for e in errors)


def test_report_contact_comes_from_settings(settings):
    settings.AWARENESS_REPORT_CONTACT_EN = "the service desk"
    settings.AWARENESS_REPORT_CONTACT_AR = "مكتب الخدمة"
    assert content.fill("Tell {report_contact} now.", "en") == "Tell the service desk now."
    assert content.fill("أبلغ {report_contact}.", "ar") == "أبلغ مكتب الخدمة."


# ---- Names and emails ----------------------------------------------------------------------------------------


@pytest.mark.parametrize("raw, expected", [
    ("  Sara   Khalid ", "Sara Khalid"),
    ("سارة خالد", "سارة خالد"),
    ("مُحَمَّد", "مُحَمَّد"),  # diacritics are kept as typed
    ("عبـــدالله", "عبدالله"),  # tatweel removed
    ("Mary-Jane O’Neil", "Mary-Jane O’Neil"),
])
def test_clean_name_accepts_real_names(raw, expected):
    assert clean_name(raw) == expected


@pytest.mark.parametrize("raw", [
    "", "S", "Sara 2", "Sara!", "admin@example.com", "Sara ‮Khalid", "Sara‏", "😀😀", "x" * 81, "- -",
])
def test_clean_name_rejects_digits_symbols_and_invisible_controls(raw):
    with pytest.raises(InvalidInput):
        clean_name(raw)


def test_names_match_ignores_diacritics_case_and_letter_variants():
    assert names_match("أحمد", "احمد")
    assert names_match("مُحَمَّد علي", "محمد  علي")
    assert names_match("fatima AL-zahra", "Fatima Al Zahra")
    assert not names_match("Sara Khalid", "Sarah Khaled")


def test_name_review_flags_only_comparable_differences():
    assert name_needs_review("Sarah Khaled", "Sara Khalid")
    assert name_needs_review("سارة محمد", "سارة خالد")
    assert not name_needs_review("سارة خالد", "Sara Khalid")  # different scripts: not comparable
    assert not name_needs_review("SARA  khalid", "Sara Khalid")
    assert not name_needs_review("أحمد علي", "احمد علي")


def test_clean_email():
    assert clean_email("  Sara@Example.COM ") == "sara@example.com"
    for bad in ("", "sara", "sara@", "a" * 250 + "@example.com"):
        with pytest.raises(InvalidInput):
            clean_email(bad)


# ---- Certificate IDs -----------------------------------------------------------------------------------------


def test_public_ids_are_random_and_well_formed():
    ids = {new_public_id() for _ in range(500)}
    assert len(ids) == 500
    pattern = re.compile(rf"^PA-[{CROCKFORD}]{{4}}-[{CROCKFORD}]{{4}}-[{CROCKFORD}]{{4}}$")
    assert all(pattern.match(i) for i in ids)


@pytest.mark.parametrize("typed", [
    "PA-7K3M-Q9TB-X2WD", "pa-7k3m-q9tb-x2wd", "PA7K3MQ9TBX2WD", "7K3M Q9TB X2WD", " 7k3m-q9tb-x2wd ",
])
def test_public_id_normalisation(typed):
    assert normalise_public_id(typed) == "PA-7K3M-Q9TB-X2WD"


def test_numbers_from_the_earlier_edition_still_normalise():
    assert normalise_public_id("ea-7k3m-q9tb-x2wd") == "EA-7K3M-Q9TB-X2WD"
    # Without a prefix both forms are looked up, current one first.
    assert public_id_candidates("7K3MQ9TBX2WD") == ["PA-7K3M-Q9TB-X2WD", "EA-7K3M-Q9TB-X2WD"]


def test_public_id_normalisation_fixes_lookalikes_and_rejects_garbage():
    assert normalise_public_id("PA-1O0I-LLLL-0000") == "PA-1001-1111-0000"
    # A body that happens to start with "EA" or "PA" is not mistaken for the prefix.
    assert normalise_public_id("EA00-0000-0000") == "PA-EA00-0000-0000"
    assert normalise_public_id("PA00-0000-0000") == "PA-PA00-0000-0000"
    for bad in ("", None, "EA-123", "EA-UUUU-0000-0000", "../../etc/passwd", "EA-7K3M-Q9TB-X2WD-EXTRA"):
        assert normalise_public_id(bad) is None
