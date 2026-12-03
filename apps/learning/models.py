from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils.translation import get_language
from django.utils.translation import gettext_lazy as _


class Bilingual:
    """Pick the Arabic or English variant of a field for the active language."""

    def localized(self, field):
        lang = "en" if (get_language() or "ar").startswith("en") else "ar"
        return getattr(self, f"{field}_{lang}")

    @property
    def title(self):
        return self.localized("title")


class Program(Bilingual, models.Model):
    slug = models.SlugField(unique=True)
    title_ar = models.CharField(max_length=200)
    title_en = models.CharField(max_length=200)
    summary_ar = models.TextField(blank=True)
    summary_en = models.TextField(blank=True)
    pass_mark = models.PositiveSmallIntegerField(
        _("pass mark (%)"), default=80, validators=[MinValueValidator(1), MaxValueValidator(100)]
    )
    max_attempts = models.PositiveSmallIntegerField(_("quiz attempts allowed"), default=3, validators=[MinValueValidator(1)])
    is_published = models.BooleanField(default=False)
    order = models.PositiveSmallIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.title_en

    @property
    def summary(self):
        return self.localized("summary")

    def lessons(self):
        return Lesson.objects.filter(module__program=self).order_by("module__order", "order")


class Module(Bilingual, models.Model):
    program = models.ForeignKey(Program, on_delete=models.CASCADE, related_name="modules")
    key = models.SlugField()
    order = models.PositiveSmallIntegerField(default=0)
    title_ar = models.CharField(max_length=200)
    title_en = models.CharField(max_length=200)
    summary_ar = models.TextField(blank=True)
    summary_en = models.TextField(blank=True)

    class Meta:
        ordering = ["order", "id"]
        constraints = [models.UniqueConstraint(fields=["program", "key"], name="module_key_unique")]

    def __str__(self):
        return self.title_en

    @property
    def summary(self):
        return self.localized("summary")


class Lesson(Bilingual, models.Model):
    module = models.ForeignKey(Module, on_delete=models.CASCADE, related_name="lessons")
    slug = models.SlugField()
    order = models.PositiveSmallIntegerField(default=0)
    title_ar = models.CharField(max_length=200)
    title_en = models.CharField(max_length=200)
    minutes = models.PositiveSmallIntegerField(default=6)
    content_ar = models.JSONField()
    content_en = models.JSONField()
    sources = models.JSONField(default=list)
    reviewed_on = models.DateField(null=True, blank=True)

    class Meta:
        ordering = ["module__order", "order", "id"]
        constraints = [models.UniqueConstraint(fields=["module", "slug"], name="lesson_slug_unique")]

    def __str__(self):
        return self.title_en

    @property
    def content(self):
        return self.localized("content")


class LessonProgress(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="lesson_progress")
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name="progress")
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    check_correct = models.BooleanField(null=True)
    check_attempts = models.PositiveSmallIntegerField(default=0)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["user", "lesson"], name="progress_once_per_lesson")]
