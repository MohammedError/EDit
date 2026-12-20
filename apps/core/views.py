from urllib.parse import urlencode

from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db import connection
from django.http import HttpResponseNotAllowed, JsonResponse
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.utils.translation import activate

from apps.accounts.roles import has_management_access, manage_access_required, permission_required_403

from .models import AuditLog


@login_required
def home(request):
    if has_management_access(request.user):
        return redirect("manage:dashboard")
    if request.user.has_perm("courses.author_course"):
        return redirect("studio:index")
    from apps.learning.views import employee_home

    return employee_home(request)


def healthz(request):
    with connection.cursor() as cursor:
        cursor.execute("SELECT 1")
    return JsonResponse({"status": "ok"})


def set_language(request):
    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])
    lang = request.POST.get("language")
    supported = {code for code, _ in settings.LANGUAGES}
    next_url = request.POST.get("next") or "/"
    if not url_has_allowed_host_and_scheme(next_url, {request.get_host()}, require_https=request.is_secure()):
        next_url = "/"
    response = redirect(next_url)
    if lang in supported:
        activate(lang)
        response.set_cookie(
            settings.LANGUAGE_COOKIE_NAME,
            lang,
            max_age=settings.LANGUAGE_COOKIE_AGE,
            samesite=settings.LANGUAGE_COOKIE_SAMESITE,
            secure=getattr(settings, "LANGUAGE_COOKIE_SECURE", False),
            httponly=True,
        )
        if request.user.is_authenticated and request.user.preferred_language != lang:
            request.user.preferred_language = lang
            request.user.save(update_fields=["preferred_language"])
    return response


@manage_access_required
def dashboard(request):
    from apps.campaigns.models import Campaign, Message
    from apps.people.models import Employee

    employees = Employee.objects.all()
    context = {
        "employee_total": employees.count(),
        "employee_active": employees.filter(employment_status=Employee.EmploymentStatus.ACTIVE).count(),
        "employee_ar": employees.filter(preferred_language="ar").count(),
        "employee_en": employees.filter(preferred_language="en").count(),
        "employee_undeliverable": employees.exclude(email_status=Employee.EmailStatus.OK).count(),
        "campaign_total": Campaign.objects.count(),
        "recent_campaigns": Campaign.objects.order_by("-created_at")[:5],
        "messages_failed": Message.objects.filter(status__in=[Message.Status.FAILED, Message.Status.BOUNCED]).count(),
    }
    return render(request, "manage/dashboard.html", context)


@permission_required_403("core.view_auditlog")
def audit_log(request):
    entries = AuditLog.objects.select_related("actor")
    action = request.GET.get("action", "").strip()
    if action:
        entries = entries.filter(action__startswith=action)
    page = Paginator(entries, 50).get_page(request.GET.get("page"))
    querystring = urlencode({"action": action}) if action else ""
    return render(request, "manage/audit_log.html", {"page": page, "action": action, "querystring": querystring})
