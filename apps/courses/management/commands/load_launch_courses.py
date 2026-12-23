"""Write the two launch courses (apps/courses/content/launch_courses.py) as drafts, through the same operations the
authoring center uses, so they are checked by the same rules. Publishing stays a human decision: the author reviews
them in the authoring center, confirms the quality review and publishes. A course with the same title is never touched."""

from django.core.management.base import BaseCommand, CommandError

from apps.accounts.models import User
from apps.courses import services
from apps.courses.content.launch_courses import COURSES
from apps.courses.models import Block, Course, Lesson


class Command(BaseCommand):
    help = "Create the launch courses as drafts for the Administrator to review and publish."

    def handle(self, *args, **options):
        author = User.objects.filter(is_superuser=True).first()
        if author is None:
            raise CommandError("No Administrator to own the courses")
        for spec in COURSES:
            if Course.objects.filter(title=spec["title"]).exists():
                self.stdout.write(f"skipped (exists): {spec['title']}")
                continue
            course = services.create_course(author, spec["title"], "")
            services.apply(author, course.pk, "course.update", {"revision": course.details_revision, "data": {
                "title": spec["title"], "summary": spec["summary"], "goal": spec["goal"], "audience": spec["audience"],
                "purpose": spec["purpose"], "scored": False, "minutes": None, "pass_mark": None, "certificate": True,
                "languages": [course.language], "cover": "", "intended": {"everyone": True}}})
            empty = list(course.modules.all())
            services.apply(author, course.pk, "outline.import", {"modules": [
                {"title": m["title"], "lessons": [x["title"] for x in m["lessons"]]} for m in spec["modules"]]})
            for module in empty:
                module.refresh_from_db()
                if not module.title and not module.lessons.filter(deleted_at=None).exists():
                    services.apply(author, course.pk, "module.delete", {"id": str(module.pk)})
            for m in spec["modules"]:
                for lesson_spec in m["lessons"]:
                    lesson = Lesson.objects.get(module__course=course, module__deleted_at=None, deleted_at=None,
                                                module__title=m["title"], title=lesson_spec["title"])
                    for index, block_spec in enumerate(lesson_spec["blocks"]):
                        found = services.apply(author, course.pk, "block.add", {"lesson": str(lesson.pk), "kind": block_spec["kind"], "index": index})
                        block = Block.objects.get(pk=found["focus"]["id"])
                        services.apply(author, course.pk, "block.update", {"id": str(block.pk), "revision": block.revision, "data": block_spec["data"]})
            course.refresh_from_db()
            left = [i["code"] for i in services.review(course)]
            self.stdout.write(f"created: {course.title} | lessons {Lesson.objects.filter(module__course=course, deleted_at=None).count()}"
                              f" | still needed before publishing {left}")
