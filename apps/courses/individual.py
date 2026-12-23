"""Training for one employee (docs/academy/individual-training.md).

The Administrator names the employee first (name and email), then writes the training with the same editor and the
same stages as any course, and ends with a review of everything and one explicit send. The course stays private:
it never opens to everyone and never reaches anyone else.

An employee who has no account yet gets no account from here. The training waits on the company's record for that
address (an employee record without a sign in, the kind an administrator adds), and registration links that record
to the new account once the address is proved (apps/accounts/registration.py), so the training is there after the
first sign in.
"""

from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db import transaction

from apps.accounts.models import User
from apps.core import audit
from apps.people.models import Employee

from .models import Course
from .services import CourseError, create_course

NAME_MAX = 200


def clean(name, email):
    """The name and address as typed, tidied; raises CourseError with a code the page words."""
    name = " ".join(str(name or "").split())[:NAME_MAX]
    email = "".join(str(email or "").split()).lower()
    if not name:
        raise CourseError("recipient_name")
    try:
        validate_email(email)
    except ValidationError:
        raise CourseError("recipient_email") from None
    return name, email


def lookup(email):
    """What the Academy knows about this address: (employee record or None, has an account it can sign in with).
    Refuses the Administrator's address and anyone the company has switched off."""
    user = User.objects.filter(email__iexact=email).first()
    if user is not None and (user.is_superuser or user.is_staff):
        raise CourseError("recipient_administrator")
    employee = Employee.objects.filter(email__iexact=email).select_related("user").first()
    if employee is not None and (employee.account_status == Employee.AccountStatus.DISABLED
                                 or employee.employment_status != Employee.EmploymentStatus.ACTIVE):
        raise CourseError("recipient_switched_off")
    if employee is not None and employee.source not in Employee.ACADEMY_SOURCES:
        employee = None  # an entry of the retired awareness experience: registration turns it into an Academy one
    has_account = bool(employee and employee.user_id and employee.user.is_active)
    return employee, has_account


@transaction.atomic
def start(user, name, email, language, request=None):
    """Step one: check the employee and open a draft training for them, titled with their name for now."""
    name, email = clean(name, email)
    lookup(email)
    title = f"تدريب {name}" if language == "ar" else f"Training for {name}"
    course = create_course(user, title, request=request, fallback=language)
    course.recipient_name, course.recipient_email = name, email
    course.save(update_fields=["recipient_name", "recipient_email"])
    audit.record("course.individual_started", request=request, actor=user, target=course, details={"has_account": lookup(email)[1]})
    return course


def recipient(course):
    """The employee a training is for, as the review shows them; nothing is stored by asking."""
    if not course.recipient_email:
        return None
    employee, has_account = lookup(course.recipient_email)
    return {"name": course.recipient_name, "email": course.recipient_email, "account": has_account,
            "language": employee.preferred_language if employee else course.language}


def employee_for(course):
    """The record the training is assigned to, at the moment of sending: the employee's own when there is one, else a
    new company record for the address (never an account: the person still registers and proves the address)."""
    employee, _ = lookup(course.recipient_email)
    if employee is None:
        employee = Employee.objects.create(full_name=course.recipient_name, email=course.recipient_email,
                                           preferred_language=course.language, source=Employee.Source.ROSTER)
        audit.record("people.record_for_training", target=employee, details={"course": str(course.pk)})
    return employee


def trainings():
    """Every training for one employee, newest first, for the section's own list."""
    return Course.objects.exclude(recipient_email="").filter(archived_at=None).order_by("-created_at")
