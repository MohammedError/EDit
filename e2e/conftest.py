"""Browser end-to-end tests.

The academy suites start their own server on a throwaway SQLite database and never touch the live stack:

    .venv\\Scripts\\python -m pytest -c e2e/pytest.ini e2e/test_studio.py e2e/test_learner.py e2e/test_refinement.py e2e/test_compatibility.py

They run in an installed browser, named by E2E_CHANNEL: `msedge` (Microsoft Edge, the default) or `chrome` (Google
Chrome). An empty E2E_CHANNEL means Playwright's own bundled Chromium, which is not installed on the owner's PC. The
run ends with a line naming the browser and its exact version, so a report never confuses Google Chrome with
Playwright Chromium.

Set E2E_SCREENSHOTS=<directory> to save screenshots of the key screens, E2E_HEADED=1 to watch.
"""

import os
from pathlib import Path

import pytest
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
SHOTS = os.environ.get("E2E_SCREENSHOTS")

BROWSERS = {"msedge": "Microsoft Edge (installed)", "chrome": "Google Chrome (installed)", "": "Playwright Chromium (bundled)"}
_RAN = {}


@pytest.fixture(scope="session")
def browser():
    channel = os.environ.get("E2E_CHANNEL", "msedge")
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel=channel or None, headless=not os.environ.get("E2E_HEADED"))
        _RAN["browser"] = f"{BROWSERS.get(channel, channel)} {browser.version}"
        yield browser
        browser.close()


def pytest_terminal_summary(terminalreporter):
    """Name the browser that actually ran, with its version, at the end of every run."""
    if "browser" in _RAN:
        terminalreporter.write_line(f"browser: {_RAN['browser']}")


def shot(page, name):
    if SHOTS:
        Path(SHOTS).mkdir(parents=True, exist_ok=True)
        page.wait_for_timeout(400)  # let entrance transitions settle
        page.screenshot(path=str(Path(SHOTS) / f"{name}.png"), full_page=True, animations="disabled")
