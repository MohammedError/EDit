"""Checking the links a course cites, from the worker (the only container with internet access).

Only public http and https addresses are opened. Every address, and every redirect on the way, is resolved first and
refused when it points at a private, loopback, link-local or reserved network, so a link can never reach the Academy's
own services. Results are kept in the cache for an hour; nothing is stored in the database.
"""

import ipaddress
import re
import socket
from urllib.parse import urljoin, urlsplit

import requests
from django.core.cache import cache

TIMEOUT = 10
MAX_LINKS = 60
MAX_REDIRECTS = 5
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; EVES ARTS Academy link check)"}


def key(course_id):
    return f"course-links:{course_id}"


def found_in(course):
    """(url, lesson id) for every link in the draft: the sources elements and links written into text."""
    from .services import tree

    seen, rows = set(), []
    for _, lessons in tree(course):
        for lesson, blocks in lessons:
            for block in blocks:
                urls = [i.get("url", "") for i in block.data.get("items", [])] if block.kind == "sources" else []
                urls += re.findall(r'href="(https?://[^"]+)"', str(block.data.get("html", "")))
                for url in urls:
                    if url and url not in seen:
                        seen.add(url)
                        rows.append((url, str(lesson.pk)))
    return rows[:MAX_LINKS]


def _public(host):
    try:
        addresses = {info[4][0] for info in socket.getaddrinfo(host, None)}
    except (socket.gaierror, UnicodeError):
        return False
    return bool(addresses) and all(ipaddress.ip_address(a.split("%")[0]).is_global for a in addresses)


def check(url):
    """The final status code, or 0 when the address cannot be reached or is not allowed."""
    for _ in range(MAX_REDIRECTS + 1):
        parts = urlsplit(url)
        if parts.scheme not in ("http", "https") or not parts.hostname or not _public(parts.hostname):
            return 0
        try:
            response = requests.head(url, headers=HEADERS, timeout=TIMEOUT, allow_redirects=False)
            if response.status_code in (403, 405, 501):  # some sites refuse HEAD: ask for the page instead
                response = requests.get(url, headers=HEADERS, timeout=TIMEOUT, allow_redirects=False, stream=True)
                response.close()
        except requests.RequestException:
            return 0
        if response.is_redirect and response.headers.get("Location"):
            url = urljoin(url, response.headers["Location"])
            continue
        return response.status_code
    return 0


def run(course_id):
    from .models import Course

    course = Course.objects.filter(pk=course_id).first()
    if course is None:
        return
    rows = found_in(course)
    bad = []
    for url, lesson in rows:
        status = check(url)
        if not 200 <= status < 400:
            bad.append({"url": url, "status": status, "lesson": lesson})
    cache.set(key(course_id), {"state": "done", "checked": len(rows), "bad": bad}, 3600)
