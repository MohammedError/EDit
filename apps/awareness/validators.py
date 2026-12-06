"""Input validation for the employee journey: names and email addresses."""

import re
import unicodedata

from django.core.exceptions import ValidationError
from django.core.validators import validate_email

NAME_MIN = 2
NAME_MAX = 80
# Letters (any script) and combining marks (Arabic diacritics) are allowed, plus these separators.
NAME_PUNCTUATION = set(" -'.’")
TATWEEL = "ـ"


class InvalidInput(ValueError):
    def __init__(self, code):
        super().__init__(code)
        self.code = code


def clean_name(raw):
    """Return the name as it should appear on a certificate, or raise InvalidInput("invalid_name").

    Rejects digits, symbols, emoji and invisible formatting characters (including bidi controls, which could be
    used to make a certificate display misleading text).
    """
    name = unicodedata.normalize("NFC", str(raw or "")).replace(TATWEEL, "")
    name = " ".join(name.split())
    if not NAME_MIN <= len(name) <= NAME_MAX:
        raise InvalidInput("invalid_name")
    letters = 0
    for ch in name:
        category = unicodedata.category(ch)
        if category.startswith("L"):
            letters += 1
        elif category.startswith("M") or ch in NAME_PUNCTUATION:
            continue
        else:
            raise InvalidInput("invalid_name")
    if letters < NAME_MIN:
        raise InvalidInput("invalid_name")
    return name


def clean_email(raw):
    email = str(raw or "").strip().lower()
    if not email or len(email) > 254:
        raise InvalidInput("invalid_email")
    try:
        validate_email(email)
    except ValidationError:
        raise InvalidInput("invalid_email") from None
    return email


_ARABIC_DIACRITICS = re.compile("[ً-ٰٟۖ-ۭ]")
_ARABIC_FOLD = str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا", "ة": "ه", "ى": "ي", "ؤ": "و", "ئ": "ي"})


def name_key(name):
    """Comparison key that ignores case, spacing, punctuation, Arabic diacritics and common letter variants."""
    text = unicodedata.normalize("NFKC", str(name or "")).casefold()
    text = _ARABIC_DIACRITICS.sub("", text).translate(_ARABIC_FOLD).replace(TATWEEL, "")
    return "".join(ch for ch in text if ch.isalnum())


def names_match(typed, roster):
    return name_key(typed) == name_key(roster)


def _is_arabic_letter(ch):
    code = ord(ch)
    return 0x0600 <= code <= 0x06FF or 0x0750 <= code <= 0x077F or 0x08A0 <= code <= 0x08FF or 0xFB50 <= code <= 0xFEFF


def _script(name):
    letters = [ch for ch in str(name or "") if ch.isalpha()]
    arabic = sum(1 for ch in letters if _is_arabic_letter(ch))
    return "arabic" if arabic * 2 > len(letters) else "other"


def name_needs_review(typed, roster):
    """True when the name an employee typed visibly differs from their roster name.

    Names written in different scripts (an Arabic name for a Latin roster entry, or the reverse) cannot be compared
    automatically, so they are not flagged; administrators still see both names on the participant page.
    """
    if _script(typed) != _script(roster):
        return False
    return not names_match(typed, roster)
