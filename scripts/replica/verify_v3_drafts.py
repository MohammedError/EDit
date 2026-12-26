# Read-only check after load_v3_drafts.py, for `manage.py shell`: what each course's draft and published version hold.
# Prints no personal data. Expected: the latest version number unchanged, the draft built from v3, no lesson shared
# between the draft and the published version (so employees, who only reach published lessons, never see the draft),
# the only review item the owner's six checks, and the experiences in place on the draft lessons.
from apps.courses import experiences, services
from apps.courses.models import Course, LessonExperience

for course in Course.objects.filter(archived_at=None).order_by("title"):
    last = course.versions.order_by("-number").first()
    if last is None:
        continue
    published = {str(lesson["id"]) for module in last.snapshot["modules"] for lesson in module["lessons"]}
    drafted = [lesson for module in course.modules.filter(deleted_at=None).order_by("position")
               for lesson in module.lessons.filter(deleted_at=None).order_by("position")]
    ids = {str(lesson.pk) for lesson in drafted}
    rows = LessonExperience.objects.filter(lesson_id__in=ids)
    parts = sum(len(experiences.parts_of(row.config)) for row in rows)
    review = sorted({item["code"] for item in services.review(course)})
    print("COURSE", course.title, "| latest version", last.number, "| published lessons", len(published),
          "| draft lessons", len(drafted), "| shared", len(published & ids), "| review", review,
          "| draft experiences", rows.count(), "parts", parts)
