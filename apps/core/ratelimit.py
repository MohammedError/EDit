"""Fixed-window rate limits on the Django cache (Redis in every real environment).

    retry_after = ratelimit.hit("otp:ip:203.0.113.5", ratelimit.Limit(20, 3600))
    if retry_after: ...  # blocked for that many seconds

Keys must never contain raw personal data; hash email addresses before using them in a key.
"""

import hashlib
import time
from dataclasses import dataclass

from django.core.cache import cache


@dataclass(frozen=True)
class Limit:
    count: int
    window: int  # seconds


def digest(value, purpose):
    """Short, purpose-bound hash for use in cache keys (never store raw emails or tokens in keys)."""
    return hashlib.sha256(f"{purpose}:{value}".encode()).hexdigest()[:32]


def hit(key, limit):
    """Count one event. Returns 0 when it is allowed, otherwise the seconds until the window resets."""
    now = int(time.time())
    reset_key = f"{key}:reset"
    if cache.add(key, 1, limit.window):
        cache.set(reset_key, now + limit.window, limit.window)
        return 0
    try:
        count = cache.incr(key)
    except ValueError:  # the window expired between add() and incr()
        cache.set(key, 1, limit.window)
        cache.set(reset_key, now + limit.window, limit.window)
        return 0
    if count > limit.count:
        reset = cache.get(reset_key) or now + limit.window
        return max(1, int(reset) - now)
    return 0


def blocked(key, limit):
    """Whether the window is already full, without counting anything (for checks that count only failures)."""
    return (cache.get(key) or 0) >= limit.count


def remaining_cooldown(key, seconds):
    """A one-shot cooldown: returns 0 and starts it if it isn't running, else the seconds left."""
    now = int(time.time())
    if cache.add(key, now + seconds, seconds):
        return 0
    until = cache.get(key) or now
    return max(1, int(until) - now)


def clear(key):
    cache.delete_many([key, f"{key}:reset"])
