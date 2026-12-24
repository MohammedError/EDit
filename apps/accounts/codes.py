"""Six-digit codes that account emails carry instead of links.

Why codes: the mail provider (Brevo Free) sends every link in a message through its own click tracker and cannot be told
not to. On 24 December 2026 that tracker stopped answering, so confirmation and reset links led nowhere while the
Academy itself was up. A code is read in the email and typed on the Academy's own page: it never depends on a link.

- 6 random digits from the operating system's generator (secrets).
- Stored only as HMAC-SHA-256 under the secret key, salted with the row's own random value, so a copy of the database
  alone does not give the codes back.
- Valid for 30 minutes and once. A newer code does not cancel the older ones: the KEEP newest stay good together,
  because emails can arrive late or out of order, and on 24 December 2026 someone typed the code of the first of two
  emails after the second had cancelled it. Using any of them uses them all.
- At most ATTEMPTS wrong tries in all across the codes that are still good, after which they are all cancelled; wrong
  tries are also counted per network address by the callers (apps.core.ratelimit). Five tries against at most three
  codes leave a 15 in 1 000 000 chance.
- Digits are accepted in any script people type them in (Arabic Indic digits too), with or without spaces.
"""

import hashlib
import hmac
import secrets
import unicodedata

from django.conf import settings

DIGITS = 6
ATTEMPTS = 5
KEEP = 3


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


def make_room(live, now):
    """Before a new code is added to `live` (the codes still good for one purpose of one account): keep the newest
    KEEP minus one, cancel the rest."""
    keep = list(live.order_by("-created_at").values_list("pk", flat=True)[:KEEP - 1])
    live.exclude(pk__in=keep).update(revoked_at=now)


def find(live, typed):
    """Lock the codes still good and return (the one typed or None, all of them). Call inside a transaction."""
    rows = list(live.select_for_update().order_by("-created_at")[:KEEP])
    return next((row for row in rows if matches(row, typed)), None), rows


def count_wrong(rows, now):
    """One more wrong try against these codes; once ATTEMPTS are reached they are all cancelled."""
    for row in rows:
        row.attempts += 1
    spent = any(row.attempts >= ATTEMPTS for row in rows)
    for row in rows:
        if spent:
            row.revoked_at = now
        row.save(update_fields=["attempts", "revoked_at"] if spent else ["attempts"])
