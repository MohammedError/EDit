"""The owner's rule for English that employees see (CLAUDE.md): no contractions and no possessive apostrophes."""

from apps.courses.strings import strings


def test_no_english_string_has_an_apostrophe():
    found = [key for key, value in strings("en").items() if isinstance(value, str) and ("'" in value or "\u2019" in value)]
    assert found == []
