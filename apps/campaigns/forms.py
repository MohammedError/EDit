from django import forms
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from .models import Campaign
from .rendering import ALLOWED_VARIABLES, unknown_variables

TEXT_FIELDS = ("subject_ar", "body_ar", "cta_label_ar", "subject_en", "body_en", "cta_label_en")


class CampaignForm(forms.ModelForm):
    class Meta:
        model = Campaign
        fields = [
            "name", "kind",
            "subject_ar", "body_ar", "cta_label_ar",
            "subject_en", "body_en", "cta_label_en",
            "experience", "program", "cta_url", "course_name_ar", "course_name_en", "due_date",
            "audience", "departments", "branches", "groups", "employees",
        ]
        widgets = {
            "body_ar": forms.Textarea(attrs={"rows": 10, "dir": "rtl", "lang": "ar"}),
            "body_en": forms.Textarea(attrs={"rows": 10, "dir": "ltr", "lang": "en"}),
            "subject_ar": forms.TextInput(attrs={"dir": "rtl", "lang": "ar"}),
            "cta_label_ar": forms.TextInput(attrs={"dir": "rtl", "lang": "ar"}),
            "course_name_ar": forms.TextInput(attrs={"dir": "rtl", "lang": "ar"}),
            "subject_en": forms.TextInput(attrs={"dir": "ltr", "lang": "en"}),
            "cta_label_en": forms.TextInput(attrs={"dir": "ltr", "lang": "en"}),
            "course_name_en": forms.TextInput(attrs={"dir": "ltr", "lang": "en"}),
            "cta_url": forms.URLInput(attrs={"dir": "ltr"}),
            "due_date": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "departments": forms.CheckboxSelectMultiple,
            "branches": forms.CheckboxSelectMultiple,
            "groups": forms.CheckboxSelectMultiple,
            "employees": forms.SelectMultiple(attrs={"size": 10}),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["program"].label_from_instance = lambda p: p.title
        self.fields["experience"].label_from_instance = lambda e: f"{e.title_ar} · {e.title_en}"
        # Hand-picking individuals requires permission to see the employee list.
        if user is not None and not user.has_perm("people.view_employee"):
            self.fields.pop("employees")
            self.fields["audience"].choices = [
                c for c in self.fields["audience"].choices if c[0] != Campaign.Audience.MANUAL
            ]

    def clean_cta_url(self):
        url = self.cleaned_data.get("cta_url", "")
        if url and not url.lower().startswith("https://") and not url.lower().startswith("http://localhost"):
            raise forms.ValidationError(_("Links must start with https://"))
        return url

    def clean(self):
        cleaned = super().clean()
        for field in TEXT_FIELDS:
            bad = unknown_variables(cleaned.get(field, ""))
            if bad:
                self.add_error(
                    field,
                    _("Unknown variable(s): %(bad)s. Allowed: %(allowed)s")
                    % {"bad": ", ".join(bad), "allowed": ", ".join("{{%s}}" % v for v in ALLOWED_VARIABLES)},
                )
        audience = cleaned.get("audience")
        needs = {
            Campaign.Audience.DEPARTMENTS: "departments",
            Campaign.Audience.BRANCHES: "branches",
            Campaign.Audience.GROUPS: "groups",
            Campaign.Audience.MANUAL: "employees",
        }
        field = needs.get(audience)
        if field and field in self.fields and not cleaned.get(field):
            self.add_error(field, _("Choose at least one."))
        target = cleaned.get("experience") or cleaned.get("program")
        has_link = cleaned.get("cta_url") or target
        if (cleaned.get("cta_label_ar") or cleaned.get("cta_label_en")) and not has_link:
            self.add_error("cta_url", _("Add the link the button should open, or choose the awareness experience."))
        if cleaned.get("kind") == Campaign.Kind.INVITATION and not (target or cleaned.get("course_name_ar")):
            self.add_error("experience", _("Choose the awareness experience this invitation is for."))
        if cleaned.get("kind") == Campaign.Kind.REMINDER and not target:
            self.add_error(
                "experience", _("Choose the awareness experience: the reminder goes only to people who haven't completed it.")
            )
        return cleaned


class LaunchForm(forms.Form):
    confirmed_count = forms.IntegerField(
        min_value=0, label=_("Type the number of recipients to confirm"),
        widget=forms.NumberInput(attrs={"inputmode": "numeric", "autocomplete": "off"}),
    )
    when = forms.ChoiceField(
        choices=[("now", _("Send now")), ("later", _("Schedule for later"))], initial="now",
        widget=forms.RadioSelect, label=_("When"),
    )
    scheduled_at = forms.DateTimeField(
        required=False, label=_("Date and time"),
        widget=forms.DateTimeInput(attrs={"type": "datetime-local"}, format="%Y-%m-%dT%H:%M"),
        input_formats=["%Y-%m-%dT%H:%M"],
    )

    def clean(self):
        cleaned = super().clean()
        if cleaned.get("when") == "later":
            at = cleaned.get("scheduled_at")
            if not at:
                self.add_error("scheduled_at", _("Choose a date and time."))
            elif at <= timezone.now():
                self.add_error("scheduled_at", _("Choose a time in the future."))
        else:
            cleaned["scheduled_at"] = None
        return cleaned


class TestEmailForm(forms.Form):
    language = forms.ChoiceField(choices=[("ar", _("Arabic")), ("en", _("English"))])


class RetryForm(forms.Form):
    include_unknown = forms.BooleanField(
        required=False,
        label=_("Also retry messages whose outcome is unknown (the employee may receive the email twice)"),
    )


class VerifyCodeForm(forms.Form):
    code = forms.CharField(max_length=6, min_length=6, label=_("Verification code"),
                           widget=forms.TextInput(attrs={"inputmode": "numeric", "autocomplete": "one-time-code", "dir": "ltr"}))
