# Load the rewritten courses (v3) as the drafts of their published courses and author their designed experiences, in
# one transaction: either all of it lands or none of it does. Nothing is published: published versions, enrolments,
# attempts, records and certificates are never touched, and employees keep seeing the published versions until the
# owner reviews and publishes each course in the Creation Center.
#
# Run in `manage.py shell` with PROGRAMS_DIR pointing at a copy of docs/academy/programs that also holds
# prepare_v3_experiences.py. It acts as each course's own owner and refuses to start if any draft differs from its last
# published version, because rebuilding that draft would replace work an author has not published.
import hashlib
import json
import os

from django.db import transaction

from apps.courses import services
from apps.courses.models import Course, CourseVersion, LessonExperience

here = os.environ["PROGRAMS_DIR"]
PROGRAMS = ["security_awareness_v3", "marketing_basics_v3", "workplace_devices_v3", "ai_at_work_v3"]
tools = dict(globals())
exec(open(os.path.join(here, "build.py"), encoding="utf-8").read(), tools)  # defines build() without running it


def experience_rows():
    return {str(lesson): hashlib.sha256(json.dumps([config, draft], sort_keys=True, default=str).encode()).hexdigest()
            for lesson, config, draft in LessonExperience.objects.values_list("lesson_id", "config", "draft")}


plan = []
for name in PROGRAMS:
    space = dict(tools)
    exec(open(os.path.join(here, name + ".py"), encoding="utf-8").read(), space)
    program = space["PROGRAM"]
    found = [c for c in Course.objects.filter(title=program["title"]["ar"], archived_at=None) if c.versions.exists()]
    if len(found) != 1:
        raise SystemExit(f"{name}: expected one published course, found {len(found)}")
    course = found[0]
    last = course.versions.order_by("-number").first()
    same = services.digest(services.snapshot(course, services.tree(course))) == last.digest
    print("DRAFT", name, "| last version", last.number, "| draft equals it", same)
    if not same:
        raise SystemExit(f"{name}: the draft has unpublished changes; nothing was loaded")
    plan.append((name, program, course, last.number))

before_rows, before_versions = experience_rows(), CourseVersion.objects.count()
with transaction.atomic():
    for name, program, course, number in plan:
        built, counts, problems = tools["build"](program, course.owner.email, next_version=True)
        print("BUILT", name, "| next version after", number, "|", counts, "| review problems", len(problems))
    os.environ["EXPERIENCE_USER"] = plan[0][2].owner.email
    exec(open(os.path.join(here, "prepare_v3_experiences.py"), encoding="utf-8").read(), dict(globals()))
    after_rows = experience_rows()
    changed = [k for k, v in before_rows.items() if after_rows.get(k) != v]
    if changed or CourseVersion.objects.count() != before_versions:
        raise SystemExit(f"an existing experience or version changed ({len(changed)}); everything was rolled back")
print("LOADED experiences before", len(before_rows), "after", len(after_rows), "| existing unchanged | versions", before_versions)
