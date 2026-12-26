"""Every live experience mounts what it is configured to show, in Arabic and English, with no console error.
Usage: python -P experience_gate.py <base>   (local replica; author preview of the version the experiences were made for)"""
import json, pathlib, sys
from playwright.sync_api import sync_playwright
base = sys.argv[1]
here = pathlib.Path(__file__).parent
pw_ = (here / "replica_password.txt").read_text().strip()
lessons = json.loads((here / "lesson_ids.json").read_text())  # the versions live when the replica was taken
versions = {"a429f793-2dba-47c0-ac83-7a89410df51d": 6, "d567083f-722c-4a93-8294-0f4c37881a10": 4,
            "86674332-2ad5-4f19-92f9-cc32ea43910c": 3, "be7ce9bd-0b9f-463e-9e5a-a044f20dfbb8": 3}
MARK = {"card": ".rule-card", "rewrite": ".rewrite", "channel": ".channels--message", "compare": ".channels:has(.channels__ways)"}
failures, checked, parts_seen = [], 0, 0
with sync_playwright() as p:
    b = p.chromium.launch(channel="msedge")
    c = b.new_context(viewport={"width": 1280, "height": 900}, reduced_motion="reduce")
    pg = c.new_page()
    errors = []
    pg.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.goto(base + "/studio/"); pg.locator("#id_username").fill("author@example.test"); pg.locator("#id_password").fill(pw_)
    pg.locator("main form .button").first.click(); pg.wait_for_load_state("networkidle")
    for course, ids in lessons.items():
        for lesson in ids:
            for language in ("ar", "en"):
                errors.clear()
                pg.goto(f"{base}/studio/courses/{course}/preview/{lesson}/?version={versions[course]}&language={language}")
                pg.wait_for_load_state("networkidle"); pg.wait_for_timeout(300)
                raw = pg.locator("#lesson-experience")
                stored = [x["type"] for x in json.loads(raw.text_content())["parts"]] if raw.count() else []
                checked += 1
                for kind in set(stored):
                    want = stored.count(kind)
                    got = pg.locator(MARK[kind]).count()
                    parts_seen += want
                    if got < want:
                        failures.append(f"{course[:8]} {lesson[:8]} {language} {kind}: {got} of {want}")
                if errors:
                    failures.append(f"{course[:8]} {lesson[:8]} {language} console: {errors[:2]}")
    b.close()
print(f"lessons x languages checked {checked}, parts expected {parts_seen}, failures {len(failures)}")
for f in failures: print(" ", f)
