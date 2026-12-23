"""The password rules, written once. The server checks them here, and the sign up and new password pages read the same
rules (`for_page`) to tick them off while the person types, so the page and the server can never disagree.

The rules are the owner's: at least 12 characters (the earlier minimum, kept), one capital English letter, one small English letter and one symbol.
On top of them, the server alone refuses passwords from the list of common ones that Django ships, because a password
on a public list of leaked passwords is guessed first whatever it contains (NIST SP 800-63B asks for such a list).
"""

import re
import string

from django.contrib.auth.password_validation import CommonPasswordValidator
from django.core.exceptions import ValidationError

MIN_LENGTH = 12  # kept from the earlier rule: lowering it would weaken accounts (OWASP and NIST read 23 December 2026)
SYMBOLS = string.punctuation  # ! " # $ % & ' ( ) * + , - . / : ; < = > ? @ [ \ ] ^ _ ` { | } ~
RULES = (
    ("length", lambda p: len(p) >= MIN_LENGTH),
    ("upper", lambda p: re.search(r"[A-Z]", p) is not None),
    ("lower", lambda p: re.search(r"[a-z]", p) is not None),
    ("symbol", lambda p: any(c in SYMBOLS for c in p)),
)
_common = CommonPasswordValidator()


def problems(password):
    """The codes of the rules this password misses, in the order the page lists them; empty when it is accepted."""
    password = password or ""
    missing = [code for code, holds in RULES if not holds(password)]
    if not missing:
        try:
            _common.validate(password)
        except ValidationError:
            missing.append("common")
    return missing


def for_page():
    """What the page needs to check the same rules as it is typed."""
    return {"min": MIN_LENGTH, "symbols": SYMBOLS}


class AcademyPasswordValidator:
    """The rules above as a Django password validator: every place that sets a password goes through it. The error
    messages are the rule codes; each page words them in its own language."""

    def validate(self, password, user=None):
        missing = problems(password)
        if missing:
            raise ValidationError(missing, code="password_rules")

    def get_help_text(self):
        return ""
