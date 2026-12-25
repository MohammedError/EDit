"""Add the painted cues of a course program to its published course IN PLACE, then publish and move learners.

Why not build.py with NEXT_VERSION=1: that rebuilds the draft with new blocks, so a learner moved to the new version
would start the changed course again. Here nothing is rebuilt: the draft blocks keep their identities and only the cue
words are written, and the cue is not part of a block's fingerprint (learning.NOT_ASKED), so a moved learner keeps
every visit, answer and attempt. Completed enrolments are never moved.

It stops without writing anything if the draft is not exactly the published version, if a program question does not
match its block, or if anything other than the review confirmation would block publishing. After publishing it checks
that no unfinished learner's progress changed and no completed enrolment was touched.

    PROGRAM=<program> OWNER=<the Administrator's email> python manage.py shell -c \
        "exec(open('docs/academy/programs/cues_in_place.py', encoding='utf-8').read())"

Run from a folder where docs/academy/programs holds the program files (on the live stack: a one-off container with
that folder mounted, as for build.py). Rehearsed on a local throwaway copy on 25 December 2026 (Work Devices:
version 3, 22 cues in both languages, the moved learner's progress unchanged)."""
import os
import sys

from django.db import transaction

sys.path.insert(0, "docs/academy/programs")
import lint  # noqa: E402

from apps.accounts.models import User  # noqa: E402
from apps.courses import language, learning, services  # noqa: E402
from apps.courses.models import Block, Course, Enrollment  # noqa: E402

name = os.environ["PROGRAM"]
program = lint.load(name)
owner = User.objects.get(email__iexact=os.environ["OWNER"])
course = Course.objects.get(title=program["title"]["ar"], archived_at=None)
latest = course.versions.first()
wanted = [b for m in program["modules"] for les in m["lessons"] for b in les["blocks"]]


def published_blocks(snap):
    return [b for m in snap["modules"] for les in m["lessons"] for b in les["blocks"]]


live = published_blocks(latest.snapshot)
draft = [b for _, lessons in services.tree(course) for _, rows in lessons for b in rows]
assert len(live) == len(draft) == len(wanted), (len(live), len(draft), len(wanted))
for p, d in zip(live, draft):  # the draft is exactly what learners have: same blocks, same content
    assert p["id"] == str(d.pk) and learning.block_print(p) == learning.block_print({"kind": d.kind, "data": d.data}), d.pk
for w, d in zip(wanted, draft):
    assert w["kind"] == d.kind and (d.kind != "question" or w["ar"]["prompt"] == d.data["prompt"]), d.pk


def standings():
    found = {}
    for e in Enrollment.objects.filter(course=course).select_related("version"):
        s = learning.Standing(e.version.snapshot, e)
        found[e.pk] = (e.version.number, e.completed_at, s.done, s.earned)
    return found


before = standings()
with transaction.atomic():
    written = 0
    for w, d in zip(wanted, draft):
        if d.kind != "question" or not w["ar"].get("cue"):
            continue
        for code in ("ar", "en"):
            block = Block.objects.get(pk=d.pk)
            words = block.data if code == course.language else language.view("question", block.data, (block.texts or {}).get(code, {}))
            services.apply(owner, course.pk, "block.update", {"id": str(block.pk), "revision": block.revision, "language": code,
                                                               "data": {**words, "cue": w[code]["cue"]}})
        written += 1
    course.refresh_from_db()
    left = [i["code"] for i in services.review(course) if i["code"] != "review_unconfirmed"]
    assert not left, left
    services.apply(owner, course.pk, "review.confirm", {"keys": list(services.REVIEW_CHECKS)})
    course.refresh_from_db()
    version = services.publish(owner, course.pk, course.revision)[0]
    learning.move_learners(owner, course.pk)
after = standings()
moved = sum(1 for pk in before if after[pk][0] != before[pk][0])
for pk, (number, completed, done, earned) in before.items():
    a = after[pk]
    if completed:
        assert a[0] == number and a[1] == completed, ("completed enrolment touched", pk)
    else:
        assert (a[2], a[3]) == (done, earned), ("progress changed", pk, (done, earned), a[2:])
snap_blocks = published_blocks(version.snapshot)
cued = sum(1 for b in snap_blocks if b["kind"] == "question" and b["data"].get("cue"))
cued_other = sum(1 for b in snap_blocks if b["kind"] == "question" and any((t or {}).get("cue") for t in (b.get("texts") or {}).values()))
print(f"{name}: version {version.number} | cues {written} written, {cued} in the version, {cued_other} in its other language"
      f" | learners {len(before)}, moved {moved}, progress kept for every unfinished one, completed untouched")
