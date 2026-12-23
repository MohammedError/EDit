"""The Academy's public address, read at the moment a link is written.

On the company computer the address of a quick tunnel can change while the services run. The watcher writes the
current one to SITE_URL_FILE, a small shared file, so links follow it without restarting anything; SITE_URL from the
environment is the fallback.

Two kinds of link:
- site_url(): the address itself. For secret, short-lived links (activation, password reset, sign-in link): the
  token goes straight to the Academy and never through a third party.
- public_url(path): for links that must keep working later (a certificate's check link and QR code, the course page
  in a certificate email, the welcome). While the Academy runs on a quick tunnel they go through the stable entry page
  (STABLE_ENTRY_URL), which opens the same path at whatever address is current then. On a stable domain they are
  plain links.
"""

import os
import re
from urllib.parse import quote

from django.conf import settings

_cache = {"mtime": None, "value": ""}
ADDRESS = re.compile(r"^https://[a-z0-9-]+(\.[a-z0-9-]+)+$")


def site_url():
    path = getattr(settings, "SITE_URL_FILE", "")
    if path:
        try:
            mtime = os.stat(path).st_mtime
            if mtime != _cache["mtime"]:
                with open(path, encoding="utf-8") as handle:
                    value = handle.read().strip().rstrip("/")
                _cache.update(mtime=mtime, value=value if ADDRESS.match(value) else "")
            if _cache["value"]:
                return _cache["value"]
        except OSError:
            pass
    return settings.SITE_URL.rstrip("/")


def public_url(path):
    base = site_url()
    entry = getattr(settings, "STABLE_ENTRY_URL", "")
    if entry and base.endswith(".trycloudflare.com"):
        return f"{entry}?to={quote(path, safe='/')}"
    return base + path
