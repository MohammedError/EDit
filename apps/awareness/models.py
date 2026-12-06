"""Records of the employee awareness experience. PostgreSQL is the source of truth for every one of them."""

import secrets

from django.conf import settings
from django.db import models
from django.db.models import Q
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from .validators import name_needs_review

LANGUAGE_CHOICES = [("ar", _("Arabic")), ("en", _("English"))]

# Crockford base32: no I, L, O or U, so IDs survive being read aloud or typed from paper.
CROCKFORD = "0123456789ABCDEFGHJKMNPQRSTVWXYZ"
_CROCKFORD_FIXES = str.maketrans({"I": "1", "L": "1", "O": "0"})


# Certificate numbers are PREFIX-XXXX-XXXX-XXXX. "PA" (Pause) is current; "EA" numbers were issued by the earlier
# employee edition and still verify.
KNOWN_ID_PREFIXES = ("PA", "EA")


def _current_prefix():
    prefix = getattr(settings, "CERTIFICATE_ID_PREFIX", "PA") or "PA"
    return prefix if len(prefix) == 2 and prefix.isalpha() else "PA"


def new_public_id():
    body = "".join(secrets.choice(CROCKFORD) for _ in range(12))  # 60 random bits, never sequential
    return f"{_current_prefix()}-{body[:4]}-{body[4:8]}-{body[8:]}"


def public_id_candidates(value):
    """Every stored form a typed certificate number could stand for (empty if it cannot be one). Typing is forgiving:
    any case, spaces or dashes, I/L read as 1 and O as 0, and the prefix may be left out."""
    raw = "".join(ch for ch in str(value or "").upper() if ch.isalnum()).translate(_CROCKFORD_FIXES)
    prefix = None
    known = tuple(dict.fromkeys((_current_prefix(), *KNOWN_ID_PREFIXES)))
    if len(raw) == 14 and raw[:2] in known:  # a 12-character body may itself start with "PA" or "EA"
        prefix, raw = raw[:2], raw[2:]
    if len(raw) != 12 or any(ch not in CROCKFORD for ch in raw):
        return []
    body = f"{raw[:4]}-{raw[4:8]}-{raw[8:]}"
    return [f"{p}-{body}" for p in ((prefix,) if prefix else known)]


def normalise_public_id(value):
    candidates = public_id_candidates(value)
    return candidates[0] if candidates else None


class Experience(models.Model):
    """Settings and version of an experience. The content itself lives in content/awareness/experience.json."""

    slug = models.SlugField(unique=True)
    title_ar = models.CharField(max_length=200)
    title_en = models.CharField(max_length=200)
    content_version = models.CharField(max_length=40)
    content_hash = models.CharField(max_length=64)
    pass_mark = models.PositiveSmallIntegerField()
    question_count = models.PositiveSmallIntegerField()
    scene_count = models.PositiveSmallIntegerField()
    is_open = models.BooleanField(_("open to employees"), default=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title_en

    def title_for(self, lang):
        return self.title_en if lang == "en" else self.title_ar


class Participation(models.Model):
    """One roster employee's journey through one experience."""

    class Status(models.TextChoices):
        IN_PROGRESS = "in_progress", _("In progress")
        PASSED = "passed", _("Completed")

    experience = models.ForeignKey(Experience, on_delete=models.PROTECT, related_name="participations")
    employee = models.ForeignKey("people.Employee", on_delete=models.PROTECT, related_name="awareness_participations")
    display_name = models.CharField(_("name typed by the employee"), max_length=80)
    language = models.CharField(max_length=2, choices=LANGUAGE_CHOICES, default="ar")
    content_version = models.CharField(max_length=40)
    scenes_seen = models.JSONField(default=list)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.IN_PROGRESS, db_index=True)
    attempts_count = models.PositiveSmallIntegerField(default=0)
    best_correct = models.PositiveSmallIntegerField(null=True, blank=True)
    started_at = models.DateTimeField(auto_now_add=True)
    verified_at = models.DateTimeField()
    last_activity_at = models.DateTimeField(default=timezone.now)
    scenes_completed_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-last_activity_at"]
        constraints = [models.UniqueConstraint(fields=["experience", "employee"], name="participation_once_per_employee")]
        permissions = [
            ("view_results", "Can view awareness results"),
            ("export_results", "Can export awareness results"),
        ]

    def __str__(self):
        return f"{self.employee.email} · {self.experience.slug}"

    @property
    def name_mismatch(self):
        return name_needs_review(self.display_name, self.employee.full_name)


class AssessmentAttempt(models.Model):
    """One pass through the questions. The first answer to each question is the one that counts."""

    participation = models.ForeignKey(Participation, on_delete=models.CASCADE, related_name="attempts")
    number = models.PositiveSmallIntegerField()
    content_version = models.CharField(max_length=40)
    # {question_key: {"option": key, "correct": bool, "at": iso-8601}}
    answers = models.JSONField(default=dict)
    correct_count = models.PositiveSmallIntegerField(default=0)
    total = models.PositiveSmallIntegerField()
    passed = models.BooleanField(null=True)
    started_at = models.DateTimeField(auto_now_add=True)
    submitted_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["participation", "number"]
        constraints = [models.UniqueConstraint(fields=["participation", "number"], name="awareness_attempt_number_unique")]

    @property
    def is_open(self):
        return self.submitted_at is None


class EmailCode(models.Model):
    """A 6-digit sign-in code. The code itself is never stored: it is derived from `nonce` with a keyed HMAC
    (server secret), so a copy of the database alone reveals no codes. Valid for 5 minutes, single use, at most
    5 wrong tries."""

    employee = models.ForeignKey("people.Employee", on_delete=models.CASCADE, related_name="awareness_codes")
    nonce = models.CharField(max_length=64, unique=True)
    requested_name = models.CharField(max_length=80)
    requested_language = models.CharField(max_length=2, choices=LANGUAGE_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    expires_at = models.DateTimeField()
    failed_attempts = models.PositiveSmallIntegerField(default=0)
    consumed_at = models.DateTimeField(null=True, blank=True)
    invalidated_at = models.DateTimeField(null=True, blank=True)
    # Honest delivery status of the email that carried the code.
    sent_at = models.DateTimeField(null=True, blank=True)
    send_error = models.CharField(max_length=40, blank=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["employee", "created_at"])]

    @property
    def is_usable(self):
        return self.consumed_at is None and self.invalidated_at is None and self.expires_at > timezone.now()


class ParticipantSession(models.Model):
    """Bearer session for the frontend. Only the SHA-256 of the token is stored; tokens expire after 2 hours."""

    participation = models.ForeignKey(Participation, on_delete=models.CASCADE, related_name="sessions")
    token_hash = models.CharField(max_length=64, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    last_used_at = models.DateTimeField(null=True, blank=True)
    revoked_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]


class AwarenessCertificate(models.Model):
    """A certificate as issued. Names and titles are snapshots: a certificate states what was true on issue."""

    class Status(models.TextChoices):
        VALID = "valid", _("Valid")
        REVOKED = "revoked", _("Revoked")

    public_id = models.CharField(max_length=20, unique=True, default=new_public_id, editable=False)
    participation = models.ForeignKey(Participation, on_delete=models.PROTECT, related_name="certificates")
    attempt = models.ForeignKey(AssessmentAttempt, null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    holder_name = models.CharField(_("name on certificate"), max_length=80)
    language = models.CharField(max_length=2, choices=LANGUAGE_CHOICES)
    experience_title_ar = models.CharField(max_length=200)
    experience_title_en = models.CharField(max_length=200)
    content_version = models.CharField(max_length=40)
    correct_count = models.PositiveSmallIntegerField()
    total = models.PositiveSmallIntegerField()
    completed_at = models.DateTimeField()
    issued_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.VALID, db_index=True)
    revoked_at = models.DateTimeField(null=True, blank=True)
    revoked_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.PROTECT, related_name="+"
    )
    revoke_reason = models.CharField(_("reason"), max_length=300, blank=True)
    replaced_by = models.OneToOneField("self", null=True, blank=True, on_delete=models.SET_NULL, related_name="replaces")
    emailed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-issued_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["participation"], condition=Q(status="valid"), name="one_valid_awareness_certificate"
            )
        ]
        permissions = [
            ("revoke_awarenesscertificate", "Can revoke awareness certificates"),
            ("reissue_awarenesscertificate", "Can reissue awareness certificates"),
        ]

    def __str__(self):
        return self.public_id

    @property
    def is_valid(self):
        return self.status == self.Status.VALID

    def title_for(self, lang):
        return self.experience_title_en if lang == "en" else self.experience_title_ar


class CertificateEvent(models.Model):
    class Action(models.TextChoices):
        ISSUED = "issued", _("Issued")
        REVOKED = "revoked", _("Revoked")
        REISSUED = "reissued", _("Reissued")

    certificate = models.ForeignKey(AwarenessCertificate, on_delete=models.CASCADE, related_name="events")
    action = models.CharField(max_length=10, choices=Action.choices)
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.PROTECT, related_name="+")
    note = models.CharField(max_length=300, blank=True)
    at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["at", "id"]
