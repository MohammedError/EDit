from django.conf import settings
from django.utils.translation import get_language_bidi

from apps.accounts.roles import has_management_access


def academy(request):
    user = getattr(request, "user", None)
    return {
        "COMPANY_NAME": settings.COMPANY_NAME,
        "TEXT_DIR": "rtl" if get_language_bidi() else "ltr",
        "EMAIL_TEST_MODE": settings.EMAIL_TEST_MODE,
        "can_manage": bool(user and user.is_authenticated and has_management_access(user)),
    }
