"""Six-digit codes that account emails carry instead of links.

Why codes: the mail provider (Brevo Free) sends every link in a message through its own click tracker and cannot be told
not to. On 24 December 2026 that tracker stopped answering, so confirmation and reset links led nowhere while the
Academy itself was up. A code is read in the email and typed on the Academy's own page: it never depends on a link.

- 6 random digits from the operating system's generator (secrets).
- Stored only as HMAC-SHA-256 under the secret key, salted with the row's own random value, so a copy of the database
  alone does not give the codes back.
- Valid for 30 minutes and once; a newer code cancels the older ones.
- At most ATTEMPTS wrong tries per code, after which it is cancelled; wrong tries are also counted per network address
  by the callers (apps.core.ratelimit). Six digits with five tries leave a 1 in 200 000 chance per code.
- Digits are accepted in any script people type them in (Arabic Indic digits too), with or without spaces.
"""

import hashlib
import hmac
import secrets
import unicodedata

from django.conf import settings

DIGITS = 6
ATTEMPTS = 5


def new():
    return f"{secrets.randbelow(10 ** DIGITS):0{DIGITS}d}"


def salt():
    """A random value for the row: stored as token_hash (unique) and mixed into the code's HMAC."""
    return hashlib.sha256(secrets.token_bytes(32)).hexdigest()


def digest(row_salt, code):
    return hmac.new(settings.SECRET_KEY.encode(), f"{row_salt}:{code}".encode(), hashlib.sha256).hexdigest()


def clean(value):
    """Only the digits of what was typed, as ASCII digits."""
    found = []
    for char in str(value or "")[:40]:
        number = unicodedata.decimal(char, None)
        if number is not None:
            found.append(str(number))
    return "".join(found)


def matches(row, typed):
    code = clean(typed)
    return len(code) == DIGITS and bool(row.code_hash) and hmac.compare_digest(row.code_hash, digest(row.token_hash, code))


def count_wrong(row, now):
    """One more wrong try on this code; the last allowed one cancels it. The caller holds the row locked."""
    row.attempts += 1
    fields = ["attempts"]
    if row.attempts >= ATTEMPTS:
        row.revoked_at = now
        fields.append("revoked_at")
    row.save(update_fields=fields)
