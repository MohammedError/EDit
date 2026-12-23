"""The transactional outbox: one row per email the platform decides to send.

A row records what was sent, to whom, in which language and what happened to it. It never stores the message body:
the content is rendered at send time from the database (a sign-in code is re-derived from its nonce), so no code,
token or certificate sits in this table, in Redis or in a log.

Statuses are deliberately precise:
- queued      waiting for a worker (also between retries after a temporary failure)
- sending     a worker has claimed it and is handing it to the mail server
- accepted    the mail server (Postal, a relay, or the local sandbox) accepted it; NOT proof of delivery
- delivered   the recipient's mail server accepted it (reported by Postal); still not proof it reached the inbox
- delayed     the mail server is retrying delivery to the recipient's server
- bounced     the recipient's server rejected it after acceptance
- failed      permanently failed before or during hand-over
- blocked     deliberately not sent (test-mode gate, pilot allowlist, daily cap, suppressed address)
- cancelled   no longer needed before sending (for example the code was replaced by a newer one)
"""

from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _


class OutboundEmail(models.Model):
    class Kind(models.TextChoices):
        VERIFY_CODE = "verify_code", _("Email confirmation code")
        SIGNIN_CODE = "signin_code", _("Sign-in code")
        WELCOME = "welcome", _("Welcome (email confirmed)")
        CERTIFICATE = "certificate", _("Certificate issued")
        CERTIFICATE_REISSUED = "certificate_reissued", _("Certificate reissued")
        CERTIFICATE_LINK = "certificate_link", _("Certificate download link")
        COURSE_PASSED = "course_passed", _("Course passed, with certificate")
        PERSONAL_COURSE = "personal_course", _("A course made available to one employee")

    class Status(models.TextChoices):
        QUEUED = "queued", _("Queued")
        SENDING = "sending", _("Handing over")
        ACCEPTED = "accepted", _("Accepted by mail server")
        DELIVERED = "delivered", _("Delivered to recipient's server")
        DELAYED = "delayed", _("Delayed")
        BOUNCED = "bounced", _("Bounced")
        FAILED = "failed", _("Failed")
        BLOCKED = "blocked", _("Not sent (blocked)")
        CANCELLED = "cancelled", _("Cancelled")

    FINAL = {Status.DELIVERED, Status.BOUNCED, Status.FAILED, Status.BLOCKED, Status.CANCELLED}

    kind = models.CharField(max_length=24, choices=Kind.choices, db_index=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.QUEUED, db_index=True)
    language = models.CharField(max_length=2, choices=[("ar", "العربية"), ("en", "English")])
    to_email = models.EmailField(max_length=254)
    person = models.ForeignKey("people.Employee", null=True, blank=True, on_delete=models.CASCADE,
                               related_name="outbound_emails")
    code = models.ForeignKey("awareness.EmailCode", null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    certificate = models.ForeignKey("awareness.AwarenessCertificate", null=True, blank=True,
                                    on_delete=models.SET_NULL, related_name="+")
    # Makes sending idempotent: the same event can never produce two emails.
    idempotency_key = models.CharField(max_length=120, unique=True)
    # Kind-specific, non-secret rendering options (for example {"resend": true}).
    options = models.JSONField(default=dict, blank=True)
    sandbox = models.BooleanField(_("sandbox (test mode)"), default=False,
                                  help_text=_("Accepted by the local test mailbox; it never left this computer."))
    attempts = models.PositiveSmallIntegerField(default=0)
    message_id = models.CharField(max_length=255, blank=True, db_index=True)
    provider_id = models.CharField(_("mail server reference"), max_length=120, blank=True, db_index=True)
    last_error = models.CharField(max_length=40, blank=True)
    last_error_detail = models.CharField(max_length=300, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)
    claimed_at = models.DateTimeField(null=True, blank=True)
    accepted_at = models.DateTimeField(null=True, blank=True)
    delivered_at = models.DateTimeField(null=True, blank=True)
    finished_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = _("outbound email")
        verbose_name_plural = _("outbound emails")
        permissions = [("view_email_log", "Can view the transactional email log"),
                       ("verify_email_provider", "Can verify the mail server")]

    def __str__(self):
        return f"{self.get_kind_display()} #{self.pk} ({self.status})"

    @property
    def masked_recipient(self):
        return mask_email(self.to_email)


def mask_email(address):
    """`ra***@ex***.com`: enough to recognise a message in the log, not enough to harvest addresses."""
    local, _, domain = (address or "").partition("@")
    if not domain:
        return "***"
    name, dot, tld = domain.rpartition(".")
    keep = 2 if len(local) > 3 else 1
    masked_domain = (name[:2] + "***" + dot + tld) if name else domain
    return f"{local[:keep]}***@{masked_domain}"


class DeliveryEvent(models.Model):
    """A status report from the mail server (Postal webhook), kept for diagnostics. No message content."""

    email = models.ForeignKey(OutboundEmail, null=True, blank=True, on_delete=models.CASCADE, related_name="events")
    # The webhook request's own id: Postal keeps it across retries, so a retried report is recorded once.
    ref = models.CharField(max_length=64, blank=True, db_index=True)
    event = models.CharField(max_length=40)
    status = models.CharField(max_length=20, blank=True)
    detail = models.CharField(max_length=300, blank=True)
    received_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-received_at"]


class ProviderVerification(models.Model):
    """Proof that the configured mail server delivered a code to an administrator's inbox. Real sending stays off
    until the current server configuration has one."""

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


def retention_days():
    return settings.OUTBOX_RETENTION_DAYS


class GraphTokenCache(models.Model):
    """The Microsoft sign-in (MSAL token cache) for the sending mailbox, encrypted with AES-256-GCM under GRAPH_TOKEN_KEY.
    It holds a refresh token, so it never leaves the database in clear: not in logs, files, Git or responses."""

    name = models.CharField(max_length=40, unique=True)
    ciphertext = models.BinaryField()
    updated_at = models.DateTimeField(auto_now=True)
