"""Courses written in the Studio. See docs/academy/02-product-architecture.md.

The draft is relational (Course > Module > Lesson > Block). Publishing copies it into a CourseVersion that never
changes. Ids are stable UUIDs and travel with every version, so later progress can follow an unchanged lesson.
"""

import uuid

from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import Q


class Course(models.Model):
    class Language(models.TextChoices):
        ARABIC = "ar", "العربية"
        ENGLISH = "en", "English"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="courses")
    title = models.CharField(max_length=200)
    goal = models.TextField(blank=True, max_length=1000)
    audience = models.CharField(max_length=300, blank=True)
    language = models.CharField(max_length=2, choices=Language.choices, default=Language.ARABIC)
    minutes = models.PositiveSmallIntegerField(null=True, blank=True, validators=[MinValueValidator(1)])
    # No default on purpose: a course with questions cannot be published until its author chooses a pass mark.
    pass_mark = models.PositiveSmallIntegerField(
        null=True, blank=True, validators=[MinValueValidator(1), MaxValueValidator(100)]
    )
    # `revision` counts every change to the draft (publishing checks it). `details_revision` counts changes to the
    # fields above only, so editing a lesson elsewhere never conflicts with editing the course details.
    revision = models.PositiveIntegerField(default=0)
    details_revision = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="+"
    )
    archived_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-updated_at"]
        permissions = [
            ("author_course", "Can create courses and edit their own"),
            ("publish_course", "Can publish the courses they can edit"),
            ("manage_all_courses", "Can open and edit every course"),
        ]

    def __str__(self):
        return self.title


class _Item(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    position = models.PositiveIntegerField(default=0)
    revision = models.PositiveIntegerField(default=0)
    # Deleting keeps the row, so a deletion can be undone.
    deleted_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        abstract = True
        ordering = ["position"]


class Module(_Item):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="modules")
    title = models.CharField(max_length=200, blank=True)

    def __str__(self):
        return self.title or "-"


class Lesson(_Item):
    module = models.ForeignKey(Module, on_delete=models.CASCADE, related_name="lessons")
    title = models.CharField(max_length=200, blank=True)

    def __str__(self):
        return self.title or "-"


class Block(_Item):
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name="blocks")
    kind = models.CharField(max_length=20)
    data = models.JSONField(default=dict)

    def __str__(self):
        return self.kind


class Asset(models.Model):
    """An uploaded image or document. Stored in the database, which is what the existing backup covers."""

    class Kind(models.TextChoices):
        IMAGE = "image", "image"
        FILE = "file", "file"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="assets")
    kind = models.CharField(max_length=5, choices=Kind.choices)
    name = models.CharField(max_length=200)
    content_type = models.CharField(max_length=100)
    size = models.PositiveIntegerField()
    width = models.PositiveIntegerField(null=True, blank=True)
    height = models.PositiveIntegerField(null=True, blank=True)
    content = models.BinaryField()
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL, related_name="+")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class CourseVersion(models.Model):
    """What was published, exactly. Append-only: a correction is a new version."""

    course = models.ForeignKey(Course, on_delete=models.PROTECT, related_name="versions")
    number = models.PositiveIntegerField()
    snapshot = models.JSONField()
    digest = models.CharField(max_length=64)
    note = models.CharField(max_length=300, blank=True)
    published_at = models.DateTimeField(auto_now_add=True)
    published_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+")

    class Meta:
        ordering = ["-number"]
        constraints = [
            models.UniqueConstraint(fields=["course", "number"], name="course_version_number_unique"),
            models.CheckConstraint(condition=Q(number__gte=1), name="course_version_number_positive"),
        ]

    def save(self, *args, **kwargs):
        if self.pk:
            raise ValueError("A published version never changes")
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValueError("A published version is never deleted")

    def __str__(self):
        return f"{self.course} v{self.number}"
