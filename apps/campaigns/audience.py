from apps.people.models import Employee

from .models import Campaign


def targeted_employees(campaign):
    """Everyone the campaign is aimed at, before excluding undeliverable addresses."""
    qs = Employee.objects.all()
    if campaign.audience == Campaign.Audience.DEPARTMENTS:
        qs = qs.filter(department__in=campaign.departments.all())
    elif campaign.audience == Campaign.Audience.BRANCHES:
        qs = qs.filter(branch__in=campaign.branches.all())
    elif campaign.audience == Campaign.Audience.GROUPS:
        qs = qs.filter(groups__in=campaign.groups.all())
    elif campaign.audience == Campaign.Audience.MANUAL:
        qs = qs.filter(pk__in=campaign.employees.values("pk"))
    if campaign.kind == Campaign.Kind.REMINDER and campaign.experience_id:
        # Reminders skip anyone who has completed the awareness experience (holds a valid certificate for it).
        from apps.awareness.models import AwarenessCertificate

        completed = AwarenessCertificate.objects.filter(
            participation__experience_id=campaign.experience_id, status=AwarenessCertificate.Status.VALID
        ).values("participation__employee_id")
        qs = qs.exclude(pk__in=completed)
    if campaign.kind == Campaign.Kind.REMINDER and campaign.program_id:
        # Reminders skip anyone who already holds a valid certificate for the program.
        from apps.certificates.models import Certificate

        finished = Certificate.objects.filter(
            program_id=campaign.program_id, status=Certificate.Status.VALID
        ).values("user_id")
        qs = qs.exclude(user_id__in=finished)
    return qs.distinct()


def eligible_employees(campaign):
    return targeted_employees(campaign).filter(
        employment_status=Employee.EmploymentStatus.ACTIVE,
        email_status=Employee.EmailStatus.OK,
    )


def audience_breakdown(campaign):
    targeted = targeted_employees(campaign)
    eligible = eligible_employees(campaign)
    return {
        "targeted": targeted.count(),
        "eligible": eligible.count(),
        "eligible_ar": eligible.filter(preferred_language="ar").count(),
        "eligible_en": eligible.filter(preferred_language="en").count(),
        "excluded_inactive": targeted.exclude(employment_status=Employee.EmploymentStatus.ACTIVE).count(),
        "excluded_undeliverable": targeted.filter(employment_status=Employee.EmploymentStatus.ACTIVE)
        .exclude(email_status=Employee.EmailStatus.OK)
        .count(),
    }
