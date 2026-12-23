import secrets

from django.conf import settings
from django.db import models
from django.db.models import Q
from django.utils.translation import get_language
from django.utils.translation import gettext_lazy as _

# No 0/O/1/I so codes can be read aloud and typed from paper without confusion.
CODE_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"


def new_code():
    body = "".join(secrets.choice(CODE_ALPHABET) for _ in range(10))  # 50 bits
    return f"EVA-{body[:5]}-{body[5:]}"


def normalise_code(value):
    raw = "".join(ch for ch in (value or "").upper() if ch.isalnum())
    if raw.startswith("EVA"):
        raw = raw[3:]
    if len(raw) != 10 or any(ch not in CODE_ALPHABET for ch in raw):
        return None
    return f"EVA-{raw[:5]}-{raw[5:]}"


class Certificate(models.Model):
    class Status(models.TextChoices):
        VALID = "valid", _("Valid")
        REVOKED = "revoked", _("Revoked")

    code = models.CharField(max_length=20, unique=True, default=new_code, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="certificates")
    program = models.ForeignKey("learning.Program", on_delete=models.PROTECT, related_name="certificates")
    attempt = models.ForeignKey("learning.QuizAttempt", null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    # Snapshots: a certificate states what was true when it was issued.
    holder_name = models.CharField(_("name on certificate"), max_length=200)
    program_title_ar = models.CharField(max_length=200)
    program_title_en = models.CharField(max_length=200)
    score = models.PositiveSmallIntegerField()
    completed_at = models.DateTimeField()
    issued_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.VALID, db_index=True)
    revoked_at = models.DateTimeField(null=True, blank=True)
    revoked_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.PROTECT, related_name="+"
    )
    revoke_reason = models.CharField(_("reason"), max_length=300, blank=True)
    replaced_by = models.OneToOneField(
        "self", null=True, blank=True, on_delete=models.SET_NULL, related_name="replaces"
    )

    class Meta:
        ordering = ["-issued_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["user", "program"], condition=Q(status="valid"), name="one_valid_certificate_per_program"
            )
        ]
        permissions = [
            ("issue_certificate", "Can issue and reissue certificates"),
            ("revoke_certificate", "Can revoke certificates"),
        ]

    def __str__(self):
        return self.code

    @property
    def is_valid(self):
        return self.status == self.Status.VALID

    @property
    def program_title(self):
        return self.program_title_en if (get_language() or "ar").startswith("en") else self.program_title_ar


class CertificateEvent(models.Model):
    class Action(models.TextChoices):
        ISSUED = "issued", _("Issued")
        REVOKED = "revoked", _("Revoked")
        REISSUED = "reissued", _("Reissued")

    certificate = models.ForeignKey(Certificate, on_delete=models.CASCADE, related_name="events")
    action = models.CharField(max_length=10, choices=Action.choices)
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.PROTECT, related_name="+")
    note = models.CharField(max_length=300, blank=True)
    at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["at", "id"]
