from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _

from apps.people.models import Branch, Department, Employee, EmployeeGroup


class Campaign(models.Model):
    class Kind(models.TextChoices):
        INVITATION = "invitation", _("Invitation")
        REMINDER = "reminder", _("Reminder (only people who haven't finished)")
        AWARENESS = "awareness", _("Awareness message")
        ANNOUNCEMENT = "announcement", _("Internal announcement")

    class Audience(models.TextChoices):
        ALL = "all", _("All active employees")
        DEPARTMENTS = "departments", _("Selected departments")
        BRANCHES = "branches", _("Selected branches")
        GROUPS = "groups", _("Selected groups")
        MANUAL = "manual", _("Hand-picked employees")

    class Status(models.TextChoices):
        DRAFT = "draft", _("Draft")
        SCHEDULED = "scheduled", _("Scheduled")
        SENDING = "sending", _("Sending")
        COMPLETED = "completed", _("Completed")
        CANCELLED = "cancelled", _("Cancelled")

    name = models.CharField(_("internal name"), max_length=200)
    kind = models.CharField(_("type"), max_length=20, choices=Kind.choices, default=Kind.INVITATION)

    subject_ar = models.CharField(_("Arabic subject"), max_length=200)
    body_ar = models.TextField(_("Arabic message"))
    cta_label_ar = models.CharField(_("Arabic button text"), max_length=60, blank=True)
    subject_en = models.CharField(_("English subject"), max_length=200)
    body_en = models.TextField(_("English message"))
    cta_label_en = models.CharField(_("English button text"), max_length=60, blank=True)
    experience = models.ForeignKey(
        "awareness.Experience", verbose_name=_("awareness experience"), null=True, blank=True,
        on_delete=models.PROTECT, related_name="campaigns",
        help_text=_("When set, the button opens the employee experience in each person's language, and reminders "
                    "skip anyone who has already completed it."),
    )
    program = models.ForeignKey(
        "learning.Program", verbose_name=_("program"), null=True, blank=True, on_delete=models.PROTECT,
        help_text=_("When set, the program name and link are filled in automatically."),
    )
    cta_url = models.URLField(_("button link"), blank=True, max_length=500)
    course_name_ar = models.CharField(_("program name (Arabic)"), max_length=200, blank=True)
    course_name_en = models.CharField(_("program name (English)"), max_length=200, blank=True)
    due_date = models.DateField(_("due date"), null=True, blank=True)

    audience = models.CharField(_("recipients"), max_length=20, choices=Audience.choices, default=Audience.ALL)
    departments = models.ManyToManyField(Department, blank=True, verbose_name=_("departments"))
    branches = models.ManyToManyField(Branch, blank=True, verbose_name=_("branches"))
    groups = models.ManyToManyField(EmployeeGroup, blank=True, verbose_name=_("groups"))
    employees = models.ManyToManyField(Employee, blank=True, verbose_name=_("employees"), related_name="+")

    status = models.CharField(max_length=12, choices=Status.choices, default=Status.DRAFT)
    test_mode = models.BooleanField(default=True, help_text="Captured at launch: whether messages went to the sandbox.")
    scheduled_at = models.DateTimeField(_("scheduled for"), null=True, blank=True)
    launched_at = models.DateTimeField(null=True, blank=True)
    launched_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="+"
    )
    started_at = models.DateTimeField(null=True, blank=True)
    finished_at = models.DateTimeField(null=True, blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        permissions = [
            ("launch_campaign", "Can launch or schedule campaigns"),
            ("send_test_email", "Can send campaign test emails to themselves"),
            ("retry_messages", "Can retry failed campaign messages"),
            ("verify_email_provider", "Can verify the email provider"),
        ]

    def __str__(self):
        return self.name

    @property
    def is_editable(self):
        return self.status == self.Status.DRAFT


class Message(models.Model):
    """One email to one recipient. The unique constraint guarantees a recipient is never queued twice."""

    class Status(models.TextChoices):
        PENDING = "pending", _("Pending")
        QUEUED = "queued", _("Queued")
        SENT = "sent", _("Sent")
        DELIVERED = "delivered", _("Delivered")
        FAILED = "failed", _("Failed")
        BOUNCED = "bounced", _("Bounced")

    campaign = models.ForeignKey(Campaign, on_delete=models.CASCADE, related_name="messages")
    employee = models.ForeignKey(Employee, null=True, on_delete=models.SET_NULL, related_name="messages")
    recipient_email = models.EmailField()
    language = models.CharField(max_length=2)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING, db_index=True)
    attempts = models.PositiveSmallIntegerField(default=0)
    claimed_at = models.DateTimeField(null=True, blank=True)
    queued_at = models.DateTimeField(null=True, blank=True)
    # Earliest time the next send attempt may run (retry back-off or the daily sending limit). A queued, unclaimed
    # message is only considered lost (and re-enqueued) once this time is well past.
    next_attempt_at = models.DateTimeField(null=True, blank=True)
    sent_at = models.DateTimeField(null=True, blank=True)
    delivered_at = models.DateTimeField(null=True, blank=True)
    failed_at = models.DateTimeField(null=True, blank=True)
    provider_message_id = models.CharField(max_length=255, blank=True, db_index=True)
    error_code = models.CharField(max_length=40, blank=True)
    last_error = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["id"]
        constraints = [models.UniqueConstraint(fields=["campaign", "employee"], name="message_once_per_recipient")]

    def __str__(self):
        return f"{self.campaign_id}:{self.recipient_email}:{self.status}"


class ProviderVerification(models.Model):
    """Proof that the configured real provider delivered a code to an administrator's inbox."""

    fingerprint = models.CharField(max_length=64, db_index=True)
    sent_to = models.EmailField()
    code_hash = models.CharField(max_length=128)
    # Empty when the code was read back automatically from the relay mailbox (`manage.py verify_mail_relay`).
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+",
                                   null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    verified_at = models.DateTimeField(null=True, blank=True)
    failed_attempts = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["-created_at"]
