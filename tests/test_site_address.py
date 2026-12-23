"""Links follow the current address without a restart, and links meant to last go through the stable entry page."""

import os
import time

from apps.core import site
from apps.courses import certificates

ENTRY = "https://pages.example.org/EDit/academy/"


def write(path, text):
    path.write_text(text, encoding="utf-8")
    later = time.time() + len(text)
    os.utime(path, (later, later))  # a new modification time, as the watcher's write gives


def test_the_address_file_wins_and_bad_content_is_ignored(tmp_path, settings):
    settings.SITE_URL = "https://fallback.example.org"
    settings.SITE_URL_FILE = str(tmp_path / "site_url")
    assert site.site_url() == "https://fallback.example.org"  # no file yet
    write(tmp_path / "site_url", "https://one-two.trycloudflare.com\n")
    assert site.site_url() == "https://one-two.trycloudflare.com"
    write(tmp_path / "site_url", "javascript:alert(1)")
    assert site.site_url() == "https://fallback.example.org"


def test_lasting_links_use_the_entry_page_only_on_a_quick_tunnel(tmp_path, settings):
    settings.STABLE_ENTRY_URL = ENTRY
    settings.SITE_URL_FILE = ""
    settings.SITE_URL = "https://three-four.trycloudflare.com"
    assert certificates.check_url("AC-AAAA-BBBB-CCCC") == ENTRY + "?to=/check/AC-AAAA-BBBB-CCCC/"
    settings.SITE_URL = "https://academy.example.org"
    assert certificates.check_url("AC-AAAA-BBBB-CCCC") == "https://academy.example.org/check/AC-AAAA-BBBB-CCCC/"


def test_secret_links_never_go_through_the_entry_page(settings, db):
    from apps.accounts import recovery
    from apps.accounts.models import User

    settings.STABLE_ENTRY_URL = ENTRY
    settings.SITE_URL_FILE = ""
    settings.SITE_URL = "https://five-six.trycloudflare.com"
    user = User.objects.create_user(email="reset.me@example.test", password="x" * 20, full_name="Reset Me")
    assert recovery.link_for(user).startswith("https://five-six.trycloudflare.com/password/new/")
