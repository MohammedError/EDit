from django import forms
from django.utils.translation import gettext_lazy as _

from .models import Employee


class EmployeeForm(forms.ModelForm):
    class Meta:
        model = Employee
        fields = [
            "full_name",
            "email",
            "preferred_language",
            "department",
            "branch",
            "job_role",
            "hired_on",
            "groups",
            "employment_status",
            "account_status",
        ]
        widgets = {"groups": forms.CheckboxSelectMultiple, "hired_on": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d")}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # An empty choice reads as nothing, not as a row of dashes.
        for field in self.fields.values():
            if getattr(field, "empty_label", None) == "---------":
                field.empty_label = ""
            elif isinstance(field, forms.ChoiceField) and not isinstance(field, forms.ModelChoiceField):
                field.choices = [(value, "" if label == "---------" else label) for value, label in field.choices]

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        clash = Employee.objects.filter(email__iexact=email)
        if self.instance.pk:
            clash = clash.exclude(pk=self.instance.pk)
        if clash.exists():
            raise forms.ValidationError(_("Another employee already uses this email address."))
        return email

    def save(self, commit=True):
        # Editing an email address clears a previous bounce: it is a new, untested address.
        if self.instance.pk and "email" in self.changed_data:
            self.instance.email_status = Employee.EmailStatus.OK
            self.instance.email_status_reason = ""
        return super().save(commit)


class ImportUploadForm(forms.Form):
    file = forms.FileField(
        label=_("Employee list (Excel .xlsx or CSV)"),
        widget=forms.ClearableFileInput(attrs={"accept": ".xlsx,.csv"}),
    )


class ImportApplyForm(forms.Form):
    update_existing = forms.BooleanField(
        required=False, initial=True, label=_("Update employees that already exist (matched by email)")
    )


class UnitForm(forms.Form):
    kind = forms.ChoiceField(choices=[("department", _("Department")), ("branch", _("Branch")), ("role", _("Job role")), ("group", _("Group"))])
    name = forms.CharField(max_length=150, label=_("Name"))
