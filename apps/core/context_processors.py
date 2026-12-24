from django.conf import settings
from django.utils.translation import get_language_bidi

from apps.accounts.roles import has_management_access


def academy(request):
    user = getattr(request, "user", None)
    return {
        "COMPANY_NAME": settings.COMPANY_NAME,
        "TEXT_DIR": "rtl" if get_language_bidi() else "ltr",
        "EMAIL_TEST_MODE": settings.EMAIL_TEST_MODE,
        # The earlier awareness product (its results, campaigns and programs) stays out of sight while it is retired.
        "LEGACY": settings.LEGACY_EMPLOYEE_PORTAL,
        "can_manage": bool(user and user.is_authenticated and has_management_access(user)),
        "SCENES": getattr(settings, "ACADEMY_SCENES", False),
    }
