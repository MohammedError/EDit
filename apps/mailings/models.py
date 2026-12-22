"""One message from a person in administration to a group of employees: a draft, then scheduled, then sent.

The outbox (apps.outbox) still sends every single email, so retries, duplicates, the daily cap and true delivery
statuses work the same for all mail. A mailing says what was meant, by whom and for whom, and keeps who it went to after
the outbox has cleared its own rows.
"""

import uuid

from django.conf import settings
from django.db import models


class Mailing(models.Model):
    class Kind(models.TextChoices):
        INVITE = "invite", "invite"
        ASSIGN = "assign", "assign"
        CONTINUE = "continue", "continue"
        DUE = "due", "due"
        RESULT = "result", "result"
        NOTICE = "notice", "notice"

    class Scope(models.TextChoices):
        ALL = "all", "all"
        DEPARTMENTS = "departments", "departments"
        BRANCHES = "branches", "branches"
        GROUPS = "groups", "groups"

    class Status(models.TextChoices):
        DRAFT = "draft", "draft"
        SCHEDULED = "scheduled", "scheduled"
        SENT = "sent", "sent"
        CANCELLED = "cancelled", "cancelled"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    kind = models.CharField(max_length=12, choices=Kind.choices, default=Kind.INVITE)
    course = models.ForeignKey("courses.Course", null=True, blank=True, on_delete=models.PROTECT, related_name="mailings")
    scope = models.CharField(max_length=12, choices=Scope.choices, default=Scope.ALL)
    departments = models.ManyToManyField("people.Department", blank=True, related_name="+")
    branches = models.ManyToManyField("people.Branch", blank=True, related_name="+")
    groups = models.ManyToManyField("people.EmployeeGroup", blank=True, related_name="+")
    # The sender's own words. A notice is made of them; in the other kinds they are an optional paragraph.
    subject_ar = models.CharField(max_length=140, blank=True)
    subject_en = models.CharField(max_length=140, blank=True)
    note_ar = models.TextField(max_length=2000, blank=True)
    note_en = models.TextField(max_length=2000, blank=True)
    rest = models.BooleanField(default=True, help_text="Leave out people who had an email about this course in the last two days")
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.DRAFT, db_index=True)
    scheduled_for = models.DateTimeField(null=True, blank=True, db_index=True)
    confirmed_count = models.PositiveIntegerField(null=True, blank=True)
    cancel_reason = models.CharField(max_length=40, blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+")
    confirmed_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.PROTECT, related_name="+")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    sent_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-updated_at"]
        permissions = [("send_mailing", "Can write, schedule and send messages to employees")]

    def __str__(self):
        return f"{self.kind} {self.pk}"


class Recipient(models.Model):
    mailing = models.ForeignKey(Mailing, on_delete=models.CASCADE, related_name="recipients")
    employee = models.ForeignKey("people.Employee", on_delete=models.CASCADE, related_name="mailings_received")
    email = models.OneToOneField("outbox.OutboundEmail", null=True, blank=True, on_delete=models.SET_NULL, related_name="mailing_row")

    class Meta:
        ordering = ["employee__full_name"]
        constraints = [models.UniqueConstraint(fields=["mailing", "employee"], name="one_row_per_person_and_mailing")]


class Broadcast(models.Model):
    """A message the Administrator sends to a list of addresses (to introduce the Academy, for example). Each address
    gets its own copy through the outbox; nobody sees anyone else's address. The list is kept only as long as the
    broadcast is, and only the Administrator sees it."""

    class Language(models.TextChoices):
        AR = "ar", "ar"
        EN = "en", "en"
        BOTH = "both", "both"

    class Action(models.TextChoices):
        SIGNUP = "signup", "signup"      # create an account
        ACADEMY = "academy", "academy"   # open the Academy
        LIBRARY = "library", "library"   # the course library
        NONE = "none", "none"

    class Status(models.TextChoices):
        DRAFT = "draft", "draft"
        SENDING = "sending", "sending"
        DONE = "done", "done"
        CANCELLED = "cancelled", "cancelled"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=140)
    language = models.CharField(max_length=4, choices=Language.choices, default=Language.BOTH)
    subject_ar = models.CharField(max_length=140, blank=True)
    subject_en = models.CharField(max_length=140, blank=True)
    preheader_ar = models.CharField(max_length=160, blank=True)
    preheader_en = models.CharField(max_length=160, blank=True)
    heading_ar = models.CharField(max_length=140, blank=True)
    heading_en = models.CharField(max_length=140, blank=True)
    body_ar = models.TextField(max_length=4000, blank=True)
    body_en = models.TextField(max_length=4000, blank=True)
    action = models.CharField(max_length=10, choices=Action.choices, default=Action.SIGNUP)
    button_ar = models.CharField(max_length=60, blank=True)
    button_en = models.CharField(max_length=60, blank=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.DRAFT, db_index=True)
    paused_at = models.DateTimeField(null=True, blank=True)
    confirmed_count = models.PositiveIntegerField(null=True, blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+")
    confirmed_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.PROTECT, related_name="+")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    confirmed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-updated_at"]

    def __str__(self):
        return self.title

    def languages(self):
        return ["ar", "en"] if self.language == self.Language.BOTH else [self.language]


class BroadcastAddress(models.Model):
    broadcast = models.ForeignKey(Broadcast, on_delete=models.CASCADE, related_name="addresses")
    email = models.EmailField(max_length=254)
    name = models.CharField(max_length=120, blank=True)  # only when the list gave one; never invented
    outbound = models.OneToOneField("outbox.OutboundEmail", null=True, blank=True, on_delete=models.SET_NULL, related_name="broadcast_row")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["email"]
        constraints = [models.UniqueConstraint(fields=["broadcast", "email"], name="one_row_per_address_and_broadcast")]
