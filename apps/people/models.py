import uuid

from django.conf import settings
from django.db import models
from django.db.models.functions import Lower
from django.utils.translation import gettext_lazy as _


class _NamedUnit(models.Model):
    name = models.CharField(_("name"), max_length=150, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        abstract = True
        ordering = ["name"]

    def __str__(self):
        return self.name


class Department(_NamedUnit):
    class Meta(_NamedUnit.Meta):
        verbose_name = _("department")
        verbose_name_plural = _("departments")


class Branch(_NamedUnit):
    class Meta(_NamedUnit.Meta):
        verbose_name = _("branch")
        verbose_name_plural = _("branches")


class EmployeeGroup(_NamedUnit):
    class Meta(_NamedUnit.Meta):
        verbose_name = _("group")
        verbose_name_plural = _("groups")


class JobRole(_NamedUnit):
    """What someone does (an accountant, a designer, a team lead), independent of where they sit. The company names
    its own roles, by hand or through the import file; none are built in."""

    class Meta(_NamedUnit.Meta):
        verbose_name = _("job role")
        verbose_name_plural = _("job roles")


class Employee(models.Model):
    """Roster entry. Deliberately minimal: only what the Academy needs (data minimisation)."""

    class Language(models.TextChoices):
        ARABIC = "ar", _("Arabic")
        ENGLISH = "en", _("English")

    class EmploymentStatus(models.TextChoices):
        ACTIVE = "active", _("Active")
        INACTIVE = "inactive", _("Inactive")

    class AccountStatus(models.TextChoices):
        NOT_INVITED = "not_invited", _("Not invited")
        INVITED = "invited", _("Invited")
        ACTIVE = "active", _("Active")
        DISABLED = "disabled", _("Disabled")

    class EmailStatus(models.TextChoices):
        OK = "ok", _("Deliverable")
        BOUNCED = "bounced", _("Bounced")
        COMPLAINED = "complained", _("Marked as spam")
        REJECTED = "rejected", _("Rejected by server")

    full_name = models.CharField(_("full name"), max_length=200)
    email = models.EmailField(_("work email"), max_length=254)
    preferred_language = models.CharField(
        _("preferred language"), max_length=2, choices=Language.choices, default=Language.ARABIC
    )
    department = models.ForeignKey(
        Department, verbose_name=_("department"), null=True, blank=True, on_delete=models.SET_NULL
    )
    branch = models.ForeignKey(Branch, verbose_name=_("branch"), null=True, blank=True, on_delete=models.SET_NULL)
    groups = models.ManyToManyField(EmployeeGroup, verbose_name=_("groups"), blank=True)
    job_role = models.ForeignKey(JobRole, verbose_name=_("job role"), null=True, blank=True, on_delete=models.SET_NULL)
    # Lets training reach people who joined recently. Empty when the company has not provided it.
    hired_on = models.DateField(_("start date"), null=True, blank=True)
    employment_status = models.CharField(
        _("employee status"), max_length=10, choices=EmploymentStatus.choices, default=EmploymentStatus.ACTIVE
    )
    account_status = models.CharField(
        _("account status"), max_length=12, choices=AccountStatus.choices, default=AccountStatus.NOT_INVITED
    )
    email_status = models.CharField(
        _("email status"), max_length=10, choices=EmailStatus.choices, default=EmailStatus.OK
    )
    email_status_reason = models.CharField(max_length=255, blank=True)
    class Source(models.TextChoices):
        ROSTER = "roster", _("Added by an administrator")
        SELF = "self", _("Registered themselves")  # the earlier awareness experience, not the Academy
        ACADEMY = "academy", _("Registered in the Academy")

    source = models.CharField(_("source"), max_length=10, choices=Source.choices, default=Source.ROSTER, db_index=True)
    # Everyone who is an employee of the Academy: added by an administrator, or registered and verified their address.
    ACADEMY_SOURCES = (Source.ROSTER, Source.ACADEMY)
    # Last time this person proved they control the address (6-digit code in the awareness experience).
    email_verified_at = models.DateTimeField(_("email verified"), null=True, blank=True)
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="employee"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["full_name"]
        verbose_name = _("employee")
        verbose_name_plural = _("employees")
        constraints = [models.UniqueConstraint(Lower("email"), name="employee_email_ci_unique")]
        permissions = [
            ("import_employees", "Can import employees from CSV/Excel"),
            ("export_employees", "Can export employee lists"),
        ]

    def save(self, *args, **kwargs):
        self.email = (self.email or "").strip().lower()
        self.full_name = " ".join((self.full_name or "").split())
        super().save(*args, **kwargs)

    @property
    def first_name(self):
        """The name to greet someone by. "عبد الله" and "أبو بكر" are one name in two words."""
        words = self.full_name.split()
        pair = len(words) > 1 and words[0].lower() in {"عبد", "أبو", "ابو", "أم", "ام", "نور", "abd", "abu", "umm"}
        return " ".join(words[:2 if pair else 1])

    @property
    def can_receive_email(self):
        return self.employment_status == self.EmploymentStatus.ACTIVE and self.email_status == self.EmailStatus.OK

    def __str__(self):
        return f"{self.full_name} <{self.email}>"

    @property
    def audit_label(self):
        """Self-registered members of the public appear in the audit log with a masked address."""
        if self.source == self.Source.SELF:
            from apps.outbox.models import mask_email

            return f"{self.first_name or '-'} <{mask_email(self.email)}>"
        return str(self)


class ImportBatch(models.Model):
    """A parsed upload awaiting review. The raw file is never stored; only validated row data."""

    class Status(models.TextChoices):
        PREVIEW = "preview", _("Awaiting review")
        APPLIED = "applied", _("Imported")
        DISCARDED = "discarded", _("Discarded")

    created_at = models.DateTimeField(auto_now_add=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+")
    original_filename = models.CharField(max_length=255)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PREVIEW)
    rows = models.JSONField(default=list)
    summary = models.JSONField(default=dict)
    applied_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]


class Portrait(models.Model):
    """An employee's photograph prepared for the Academy (apps/people/portraits.py, docs/academy/experience/decisions.md
    D5). The original is kept exactly as received and never modified; what is shown is a derivative made from it by
    recorded, global, identity-preserving steps, and can be made again at any time.

    Nothing is shown until the Administrator approves it, and only where the employee agreed: inside the Academy for
    signed-in employees, or also on the public welcome page. Photographs kept for IT administration are not assumed
    to be approved for either."""

    class Visibility(models.TextChoices):
        HIDDEN = "hidden", "hidden"
        ACADEMY = "academy", "academy"
        PUBLIC = "public", "public"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    employee = models.OneToOneField(Employee, on_delete=models.CASCADE, related_name="portrait")
    original = models.BinaryField()
    original_sha256 = models.CharField(max_length=64)
    original_name = models.CharField(max_length=200, blank=True)
    received_at = models.DateTimeField(auto_now_add=True)
    quality = models.JSONField(default=dict)
    processing = models.JSONField(default=list)
    focus_x = models.FloatField(default=0.5)
    focus_y = models.FloatField(default=0.38)
    derived = models.BinaryField(null=True, blank=True)
    small = models.BinaryField(null=True, blank=True)
    visibility = models.CharField(max_length=10, choices=Visibility.choices, default=Visibility.HIDDEN)
    consent_note = models.CharField(max_length=300, blank=True)
    approved_at = models.DateTimeField(null=True, blank=True)
    approved_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="+")

    def __str__(self):
        return f"{self.employee} portrait"
