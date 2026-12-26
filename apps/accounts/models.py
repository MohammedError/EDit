from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.core.exceptions import ValidationError
from django.db import models
from django.utils.translation import gettext_lazy as _


class UserManager(BaseUserManager):
    use_in_migrations = True

    def _create_user(self, email, password, **extra):
        if not email:
            raise ValueError("Email is required")
        email = self.normalize_email(email).lower()
        user = self.model(email=email, **extra)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, email, password=None, **extra):
        extra.setdefault("is_staff", False)
        extra.setdefault("is_superuser", False)
        return self._create_user(email, password, **extra)

    def create_superuser(self, email, password=None, **extra):
        extra["is_staff"] = True
        extra["is_superuser"] = True
        return self._create_user(email, password, **extra)

    def get_by_natural_key(self, username):
        return self.get(email__iexact=username)


class User(AbstractUser):
    class Language(models.TextChoices):
        ARABIC = "ar", _("Arabic")
        ENGLISH = "en", _("English")

    username = None
    email = models.EmailField(_("email address"), unique=True)
    full_name = models.CharField(_("full name"), max_length=200, blank=True)
    preferred_language = models.CharField(
        _("preferred language"), max_length=2, choices=Language.choices, default=Language.ARABIC
    )
    # Light, dark or the device's own setting (apps/core/theme.py). The database default keeps an older release able to
    # create accounts if this one is rolled back.
    theme = models.CharField(max_length=6, choices=[("system", "system"), ("light", "light"), ("dark", "dark")],
                             default="system", db_default="system")
    # A short sound made in the browser when a finished painting is unveiled; off until the person turns it on.
    celebration_sound = models.BooleanField(default=False, db_default=False)
    # The Administrator's own sign-in name, chosen through the activation link and used only on the administrator
    # sign-in page. Employees never have one: they sign in with their email address on the employee page.
    admin_username = models.CharField(max_length=32, unique=True, null=True, blank=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    objects = UserManager()

    def save(self, *args, **kwargs):
        self.email = (self.email or "").strip().lower()
        # There is exactly one Administrator. No path (a form, the admin site, a script, a crafted request) can make a
        # second one: the rule sits here, under all of them. It is created once with `manage.py create_administrator`.
        if self.is_superuser and type(self).objects.filter(is_superuser=True).exclude(pk=self.pk).exists():
            raise ValidationError("There is already an Administrator; there can only be one.")
        if self.admin_username and not self.is_superuser:
            raise ValidationError("Only the Administrator has an administrator username.")
        self.admin_username = (self.admin_username or "").strip().lower() or None
        super().save(*args, **kwargs)

    def get_full_name(self):
        return self.full_name or self.email

    def get_short_name(self):
        return (self.full_name or self.email).split()[0]

    def __str__(self):
        return self.email


class LoginToken(models.Model):
    """Single-use email sign-in link. Only the SHA-256 hash of the token is stored."""

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="login_tokens")
    token_hash = models.CharField(max_length=64, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    used_at = models.DateTimeField(null=True, blank=True)
    next_url = models.CharField(max_length=300, blank=True)

    class Meta:
        indexes = [models.Index(fields=["user", "created_at"])]


class EmailVerification(models.Model):
    """Proof that someone controls an address: the code in the email that confirms a new account or lets its owner
    choose a new password, or a confirmation link the Administrator hands over directly. It lasts 30 minutes, works
    once, and a newer one makes the older ones stop working.

    Email carries a code, never a link: the mail provider sends every link in a message through its own click tracker,
    and when that tracker failed on 24 December 2026 nobody could confirm an account. A code is typed on the Academy's
    own page, so it reaches us whatever happens to links.

    token_hash: for a link, the SHA-256 of its token. For a code, a random value that also salts code_hash.
    code_hash: HMAC-SHA-256 of the code under the secret key (apps/accounts/codes.py); empty for a link."""

    class Purpose(models.TextChoices):
        VERIFY = "verify", "verify"
        RESET = "reset", "reset"

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="email_verifications")
    purpose = models.CharField(max_length=10, choices=Purpose.choices, default=Purpose.VERIFY)
    token_hash = models.CharField(max_length=64, unique=True)
    code_hash = models.CharField(max_length=64, blank=True, default="")
    attempts = models.PositiveSmallIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    used_at = models.DateTimeField(null=True, blank=True)
    revoked_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        indexes = [models.Index(fields=["user", "created_at"])]


class AdminLink(models.Model):
    """A single-use, time-limited link for the one Administrator: the activation invitation (choose a username and a
    password) or a password recovery. Only the SHA-256 hash of the token is stored. Opening the link does not use it
    (mail scanners open links); only submitting the form does, and a newer link makes the older ones stop working."""

    class Purpose(models.TextChoices):
        ACTIVATE = "activate", "activate"
        RECOVER = "recover", "recover"

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="admin_links")
    purpose = models.CharField(max_length=10, choices=Purpose.choices)
    token_hash = models.CharField(max_length=64, unique=True)
    # Recovery is a code typed on the recovery page, as for employees (see EmailVerification); the invitation stays a link.
    code_hash = models.CharField(max_length=64, blank=True, default="")
    attempts = models.PositiveSmallIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    used_at = models.DateTimeField(null=True, blank=True)
    revoked_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        indexes = [models.Index(fields=["user", "created_at"])]
