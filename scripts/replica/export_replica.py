# Read only export of course content (no people, no records) for a local replica.
import json, sys
from django.core import serializers
from apps.courses.models import Course, Module, Lesson, Block, Asset, CourseVersion, CourseOpening, LessonExperience
courses = Course.objects.filter(versions__isnull=False).distinct()
objs = list(courses)
objs += list(Module.objects.filter(course__in=courses))
objs += list(Lesson.objects.filter(module__course__in=courses))
objs += list(Block.objects.filter(lesson__module__course__in=courses))
objs += list(Asset.objects.filter(course__in=courses))
objs += list(CourseVersion.objects.filter(course__in=courses))
objs += list(CourseOpening.objects.filter(course__in=courses))
objs += list(LessonExperience.objects.all())
data = json.loads(serializers.serialize("json", objs))
sys.stdout.write("REPLICA" + json.dumps(data, ensure_ascii=False) + "\n")
