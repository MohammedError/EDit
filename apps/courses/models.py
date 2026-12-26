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
    """One course, whatever languages it is offered in. The structure (modules, lessons, activities, what counts) is
    shared; the words are kept per language. `language` is the one the author writes first, and every other language
    in `languages` is a version of the same words (see language.py)."""

    class Language(models.TextChoices):
        ARABIC = "ar", "العربية"
        ENGLISH = "en", "English"

    class Purpose(models.TextChoices):
        """What the training is for. It decides the starting structure and the sensible defaults, nothing more."""
        PROCEDURE = "procedure", "procedure"    # how to carry out a task, step by step
        POLICY = "policy", "policy"             # know a rule and confirm having read it
        PRACTICE = "practice", "practice"       # decide what to do in situations from the work
        ONBOARDING = "onboarding", "onboarding"  # a path for people who are new to the company or a role
        KNOWLEDGE = "knowledge", "knowledge"    # measure what someone knows

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="courses")
    title = models.CharField(max_length=200)
    summary = models.TextField(blank=True, max_length=600)  # what the course is about; `goal` is what it is for
    goal = models.TextField(blank=True, max_length=1000)
    # Who the course was written for, in words, for the learner's cover page. Not who receives it: that is an Assignment.
    audience = models.CharField(max_length=300, blank=True)
    language = models.CharField(max_length=2, choices=Language.choices, default=Language.ARABIC)
    languages = models.JSONField(default=list, blank=True)  # every language it is offered in, `language` first
    texts = models.JSONField(default=dict, blank=True)  # {"en": {"title": ..., "summary": ..., ...}} for the others
    purpose = models.CharField(max_length=12, choices=Purpose.choices, blank=True)
    # The people the author has in mind, as a rule over the company's own units (audience.py). It informs the
    # languages to write and is the starting point when someone assigns the course; it assigns nobody by itself.
    intended = models.JSONField(default=dict, blank=True)
    # Whether required questions add up to a score with a pass mark (True), only help people practise (False), or the
    # author has not said yet (None, which stops publishing while there are required questions).
    scored = models.BooleanField(null=True, blank=True)
    minutes = models.PositiveSmallIntegerField(null=True, blank=True, validators=[MinValueValidator(1)])
    # No default on purpose: a course with questions cannot be published until its author chooses a pass mark.
    pass_mark = models.PositiveSmallIntegerField(
        null=True, blank=True, validators=[MinValueValidator(1), MaxValueValidator(100)]
    )
    cover = models.CharField(max_length=20, blank=True)  # a name in covers.py; blank means the steady default
    certificate = models.BooleanField(default=True)
    # A training for one employee (apps/courses/individual.py): who it is for, as the Administrator named them first.
    recipient_name = models.CharField(max_length=200, blank=True, default="")
    recipient_email = models.EmailField(blank=True, default="")
    # The author's review before publishing: which checks were confirmed, and the exact draft they were confirmed for
    # ({"digest": ..., "keys": [...]}). Any change to the draft after that makes the review due again.
    checks = models.JSONField(default=dict, blank=True)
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
    # Open in the library: any employee may enrol themselves in the published version. Only the Administrator opens it.
    library_since = models.DateTimeField(null=True, blank=True)
    library_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="+")

    class Meta:
        ordering = ["-updated_at"]
        permissions = [
            ("author_course", "Can create courses and edit their own"),
            ("publish_course", "Can publish the courses they can edit"),
            ("manage_all_courses", "Can open and edit every course"),
        ]

    def __str__(self):
        return self.title

    @property
    def offered(self):
        """The languages it is offered in, the first-written one first, never empty."""
        rest = [x for x in (self.languages or []) if x in self.Language.values and x != self.language]
        return [self.language, *dict.fromkeys(rest)]


class _Item(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    position = models.PositiveIntegerField(default=0)
    revision = models.PositiveIntegerField(default=0)
    # Deleting keeps the row, so a deletion can be undone.
    deleted_at = models.DateTimeField(null=True, blank=True)
    texts = models.JSONField(default=dict, blank=True)  # the words in the course's other languages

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


# ---- Learning ------------------------------------------------------------------------------------------------------

class CourseOpening(models.Model):
    """Who a published course is open to. Closing it stops new starts; people who began can finish."""

    class Scope(models.TextChoices):
        ALL = "all", "all"
        DEPARTMENTS = "departments", "departments"
        BRANCHES = "branches", "branches"
        GROUPS = "groups", "groups"

    course = models.OneToOneField(Course, on_delete=models.CASCADE, related_name="opening")
    scope = models.CharField(max_length=12, choices=Scope.choices, default=Scope.ALL)
    departments = models.ManyToManyField("people.Department", blank=True, related_name="+")
    branches = models.ManyToManyField("people.Branch", blank=True, related_name="+")
    groups = models.ManyToManyField("people.EmployeeGroup", blank=True, related_name="+")
    due_on = models.DateField(null=True, blank=True)
    opened_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+")
    opened_at = models.DateTimeField()
    closed_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.course} ({self.scope})"


class Assignment(models.Model):
    """A decision that a group of employees takes a published version of a course, recorded as it was made: the rule
    that chose them, the people it reached on the day (AssignmentMember), whether it is required and by when.
    Publishing a course assigns it to nobody; assigning it is a separate act by someone allowed to."""

    class LanguagePolicy(models.TextChoices):
        SKIP = "skip", "skip"            # people whose language is not ready are left out and listed as such
        FALLBACK = "fallback", "fallback"  # they receive it in the course's first language

    course = models.ForeignKey(Course, on_delete=models.PROTECT, related_name="assignments")
    version = models.ForeignKey(CourseVersion, on_delete=models.PROTECT, related_name="assignments")
    required = models.BooleanField(default=True)
    rule = models.JSONField(default=dict)
    due_on = models.DateField(null=True, blank=True)
    note = models.CharField(max_length=400, blank=True)  # the assigner's own words to the people, shown with it
    language_policy = models.CharField(max_length=10, choices=LanguagePolicy.choices, default=LanguagePolicy.SKIP)
    # People who match the rule later (a new joiner, someone who moves to the unit) are added, each with their own date.
    keep_adding = models.BooleanField(default=True)
    # A course made available to one employee only: nobody else reaches it, and it never opens in the library.
    personal = models.BooleanField(default=False)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+")
    created_at = models.DateTimeField(auto_now_add=True)
    ended_at = models.DateTimeField(null=True, blank=True)
    ended_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.PROTECT, related_name="+")

    class Meta:
        ordering = ["-created_at"]
        permissions = [("assign_course", "Can assign published courses to employees")]

    def __str__(self):
        return f"{self.course} ({self.created_at:%Y-%m-%d})"


class AssignmentMember(models.Model):
    """One person an assignment reached, why, and in which language. Kept when they later stop matching."""

    assignment = models.ForeignKey(Assignment, on_delete=models.CASCADE, related_name="members")
    employee = models.ForeignKey("people.Employee", on_delete=models.PROTECT, related_name="course_assignments")
    language = models.CharField(max_length=2, choices=Course.Language.choices)
    reason = models.JSONField(default=list)  # [[dimension, label], ...] that matched, e.g. [["departments", "..."]]
    added_at = models.DateTimeField(auto_now_add=True)
    removed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["assignment", "employee"], name="one_member_per_assignment")]


class Enrollment(models.Model):
    """One employee taking one course, on the version they began with (or were explicitly moved to)."""

    course = models.ForeignKey(Course, on_delete=models.PROTECT, related_name="enrollments")
    employee = models.ForeignKey("people.Employee", on_delete=models.PROTECT, related_name="course_enrollments")
    version = models.ForeignKey(CourseVersion, on_delete=models.PROTECT, related_name="enrollments")
    assignment = models.ForeignKey(Assignment, null=True, blank=True, on_delete=models.PROTECT, related_name="enrollments")
    language = models.CharField(max_length=2, blank=True)  # the language they read it in; they may change it
    started_at = models.DateTimeField(auto_now_add=True)
    last_activity_at = models.DateTimeField(auto_now_add=True)
    # When the employee unveiled the finished painting (the ceremony on the result page, learner.js). Once, on any
    # device; empty for every enrolment that predates it, which then shows the ceremony on its next visit.
    unveiled_at = models.DateTimeField(null=True, blank=True)
    moved = models.BooleanField(default=False)  # moved to a newer version and not told about it yet
    completed_at = models.DateTimeField(null=True, blank=True)
    score = models.PositiveSmallIntegerField(null=True, blank=True)  # percent; empty when there is nothing to score
    passed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["course", "employee"], name="one_enrollment_per_course")]
        permissions = [
            ("view_course_results", "Can see who took a course and their results"),
            ("manage_course_results", "Can grant attempts and revoke or reissue course certificates"),
        ]

    def __str__(self):
        return f"{self.employee} / {self.course}"


class LessonVisit(models.Model):
    enrollment = models.ForeignKey(Enrollment, on_delete=models.PROTECT, related_name="visits")
    lesson_id = models.UUIDField()
    content = models.CharField(max_length=32)  # fingerprint of what was opened
    opened_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["enrollment", "lesson_id", "content"], name="one_visit_per_content")]


class ActivityRecord(models.Model):
    """Where one activity stands for one learner. Done (answered, ticked, confirmed) and passed are separate."""

    enrollment = models.ForeignKey(Enrollment, on_delete=models.PROTECT, related_name="records")
    block_id = models.UUIDField()
    content = models.CharField(max_length=32)
    kind = models.CharField(max_length=20)
    state = models.JSONField(default=dict)
    done_at = models.DateTimeField(null=True, blank=True)
    passed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["enrollment", "block_id", "content"], name="one_record_per_content")]


class Attempt(models.Model):
    """Every answer to every question, as it was given. Append-only."""

    enrollment = models.ForeignKey(Enrollment, on_delete=models.PROTECT, related_name="attempts")
    version = models.ForeignKey(CourseVersion, on_delete=models.PROTECT, related_name="+")
    block_id = models.UUIDField()
    content = models.CharField(max_length=32)
    number = models.PositiveIntegerField()
    answer = models.JSONField()
    passed = models.BooleanField()
    score = models.PositiveSmallIntegerField()
    points = models.PositiveSmallIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]
        constraints = [models.UniqueConstraint(fields=["enrollment", "block_id", "number"], name="attempt_number_once")]

    def save(self, *args, **kwargs):
        if self.pk:
            raise ValueError("An attempt never changes")
        super().save(*args, **kwargs)


class AttemptGrant(models.Model):
    """Extra attempts at one question, given to one learner by an administrator. The attempts already made stay."""

    enrollment = models.ForeignKey(Enrollment, on_delete=models.PROTECT, related_name="grants")
    block_id = models.UUIDField()
    content = models.CharField(max_length=32)
    extra = models.PositiveSmallIntegerField(default=1)
    granted_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+")
    granted_at = models.DateTimeField(auto_now_add=True)


class CourseCertificate(models.Model):
    """A certificate as issued. Name and title are copies: it states what was true on the day."""

    class Status(models.TextChoices):
        VALID = "valid", "valid"
        REVOKED = "revoked", "revoked"

    public_id = models.CharField(max_length=20, unique=True, editable=False)
    enrollment = models.ForeignKey(Enrollment, on_delete=models.PROTECT, related_name="certificates")
    holder_name = models.CharField(max_length=200)
    title = models.CharField(max_length=200)
    language = models.CharField(max_length=2, choices=Course.Language.choices)
    cover = models.CharField(max_length=20)
    completed_at = models.DateTimeField()
    issued_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.VALID)
    revoked_at = models.DateTimeField(null=True, blank=True)
    revoked_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.PROTECT, related_name="+")
    revoke_reason = models.CharField(max_length=300, blank=True)
    replaced_by = models.OneToOneField("self", null=True, blank=True, on_delete=models.SET_NULL, related_name="replaces")

    class Meta:
        ordering = ["-issued_at"]
        constraints = [models.UniqueConstraint(fields=["enrollment"], condition=Q(status="valid"), name="one_valid_course_certificate")]

    def __str__(self):
        return self.public_id

    @property
    def shown_id(self):
        """The number as people read it, with spaces between its groups."""
        return self.public_id.replace("-", " ")

    @property
    def art(self):
        """The artwork on it. Certificates issued with the first family of covers show each one's successor."""
        from . import covers

        return covers.known(self.cover) or covers.NAMES[0]


class DraftBackup(models.Model):
    """The draft as it was just before an older version replaced it, so that can be taken back too."""

    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="backups")
    snapshot = models.JSONField()
    replaced_with = models.PositiveIntegerField()
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]


class LessonExperience(models.Model):
    """A designed experience shown over one lesson's own content (apps/courses/experiences.py): a list of parts, each
    of a registered type. Presentation only: the lesson's words, activities, answers, progress, assessment and
    certificates are untouched. Authors edit the draft in the Creation Center; whoever may publish courses publishes it.
    On the learner's page every part is checked against the lesson as published, and a part that does not fit (a later
    version changed the lesson) is left out, so nothing broken is ever shown."""

    class Kind(models.TextChoices):
        CHANNELS = "channels", "Channel map"
        DESIGNED = "designed", "Designed experience"

    lesson_id = models.CharField(max_length=36, unique=True)  # the draft lesson's key, the same in every version it publishes
    kind = models.CharField(max_length=20, choices=Kind.choices, default=Kind.DESIGNED)
    config = models.JSONField(default=dict)  # what employees see: {"parts": [...]}
    draft = models.JSONField(default=dict, blank=True)  # what the author is preparing, the same shape
    active = models.BooleanField(default=True)
    note = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    published_at = models.DateTimeField(null=True, blank=True)
    published_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="+")

    def __str__(self):
        return f"{self.kind} {self.lesson_id}"
