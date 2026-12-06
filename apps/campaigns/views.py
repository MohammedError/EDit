from django.conf import settings
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.translation import gettext as _
from django.views.decorators.clickjacking import xframe_options_sameorigin
from django.views.decorators.http import require_POST

from apps.accounts.roles import permission_required_403
from apps.core import audit
from apps.people.models import Department

from . import email_service, services
from .audience import audience_breakdown
from .defaults import DEFAULTS
from .forms import CampaignForm, LaunchForm, RetryForm, TestEmailForm, VerifyCodeForm
from .models import Campaign, Message
from .rendering import ALLOWED_VARIABLES, render_campaign_email

CAMPAIGN_ERRORS = {
    "not_draft": lambda: _("Only draft campaigns can be launched."),
    "provider_not_verified": lambda: _("Real sending is blocked until the email provider is configured and verified."),
    "no_recipients": lambda: _("This campaign has no eligible recipients."),
    "count_mismatch": lambda: _("The number you typed does not match the current number of recipients. Please check and try again."),
    "test_mode_on": lambda: _("Test mode is on. Turn it off in the server configuration before verifying a real provider."),
}


def _current_experience():
    """The awareness experience new invitations and reminders point to by default (None if its content is broken)."""
    from apps.awareness import content, services as awareness

    try:
        return awareness.current_experience()
    except content.ContentError:
        return None


def message_stats(campaign):
    counts = dict(campaign.messages.values_list("status").annotate(n=Count("id")).values_list("status", "n"))
    stats = {status: counts.get(status, 0) for status in Message.Status.values}
    stats["total"] = sum(counts.values())
    stats["accepted"] = stats["sent"] + stats["delivered"]
    return stats


@permission_required_403("campaigns.view_campaign")
def campaign_list(request):
    campaigns = Campaign.objects.annotate(
        recipients=Count("messages"),
        problems=Count("messages", filter=Q(messages__status__in=[Message.Status.FAILED, Message.Status.BOUNCED])),
    )
    page = Paginator(campaigns, 20).get_page(request.GET.get("page"))
    return render(request, "campaigns/campaign_list.html", {"page": page})


@permission_required_403("campaigns.add_campaign")
def campaign_create(request):
    kind = request.GET.get("kind", Campaign.Kind.INVITATION)
    initial = {"kind": kind, **DEFAULTS.get(kind, DEFAULTS["invitation"])}
    if kind in (Campaign.Kind.INVITATION, Campaign.Kind.REMINDER):
        initial["experience"] = _current_experience()
    form = CampaignForm(request.POST or None, initial=initial, user=request.user)
    if request.method == "POST" and form.is_valid():
        campaign = form.save(commit=False)
        campaign.created_by = request.user
        campaign.save()
        form.save_m2m()
        audit.record("campaign.create", request=request, target=campaign)
        messages.success(request, _("Draft saved. Preview it and send yourself a test before launching."))
        return redirect("campaigns:detail", pk=campaign.pk)
    return render(request, "campaigns/campaign_form.html", {"form": form, "variables": ALLOWED_VARIABLES, "is_new": True})


@permission_required_403("campaigns.change_campaign")
def campaign_edit(request, pk):
    campaign = get_object_or_404(Campaign, pk=pk)
    if not campaign.is_editable:
        messages.error(request, _("This campaign was already launched and can no longer be edited."))
        return redirect("campaigns:detail", pk=pk)
    form = CampaignForm(request.POST or None, instance=campaign, user=request.user)
    if request.method == "POST" and form.is_valid():
        form.save()
        audit.record("campaign.update", request=request, target=campaign, details={"fields": form.changed_data})
        messages.success(request, _("Changes saved."))
        return redirect("campaigns:detail", pk=pk)
    return render(
        request, "campaigns/campaign_form.html",
        {"form": form, "campaign": campaign, "variables": ALLOWED_VARIABLES, "is_new": False},
    )


@permission_required_403("campaigns.view_campaign")
def campaign_detail(request, pk):
    campaign = get_object_or_404(Campaign, pk=pk)
    context = {
        "campaign": campaign,
        "stats": message_stats(campaign),
        "breakdown": audience_breakdown(campaign) if campaign.status in (Campaign.Status.DRAFT, Campaign.Status.SCHEDULED) else None,
        "test_form": TestEmailForm(initial={"language": request.user.preferred_language}),
        "retry_form": RetryForm(),
        "failed_count": campaign.messages.filter(status=Message.Status.FAILED).count(),
        "unknown_count": campaign.messages.filter(status=Message.Status.FAILED, error_code="outcome_unknown").count(),
    }
    return render(request, "campaigns/campaign_detail.html", context)


@xframe_options_sameorigin
@permission_required_403("campaigns.view_campaign")
def campaign_preview(request, pk, language):
    campaign = get_object_or_404(Campaign, pk=pk)
    sample_name = _("Sara") if language == "ar" else "Sara"
    rendered = render_campaign_email(campaign, first_name=sample_name, language=language)
    response = HttpResponse(rendered.html)
    response.email_preview = True
    return response


@require_POST
@permission_required_403("campaigns.send_test_email")
def campaign_test(request, pk):
    campaign = get_object_or_404(Campaign, pk=pk)
    form = TestEmailForm(request.POST)
    if form.is_valid():
        result = services.send_test(campaign, request.user, language=form.cleaned_data["language"], request=request)
        if result.ok:
            where = _("the test mailbox (sandbox)") if settings.EMAIL_TEST_MODE else request.user.email
            messages.success(request, _("Test email handed to the mail server for %(where)s. Check that it arrived and looks right.") % {"where": where})
        else:
            messages.error(request, _("The test email could not be sent: %(error)s") % {"error": result.error_code})
    return redirect("campaigns:detail", pk=pk)


@permission_required_403("campaigns.launch_campaign")
def campaign_launch(request, pk):
    campaign = get_object_or_404(Campaign, pk=pk)
    if campaign.status != Campaign.Status.DRAFT:
        return redirect("campaigns:detail", pk=pk)
    breakdown = audience_breakdown(campaign)
    form = LaunchForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        try:
            services.launch(
                campaign, request.user,
                confirmed_count=form.cleaned_data["confirmed_count"],
                scheduled_at=form.cleaned_data["scheduled_at"],
                request=request,
            )
        except services.CampaignError as exc:
            messages.error(request, CAMPAIGN_ERRORS[exc.code]())
        else:
            messages.success(request, _("Campaign launched. Messages are being sent in the background."))
            return redirect("campaigns:detail", pk=pk)
    return render(
        request, "campaigns/campaign_launch.html",
        {
            "campaign": campaign, "form": form, "breakdown": breakdown,
            "sending_allowed": email_service.sending_allowed(),
            "subject_ar": render_campaign_email(campaign, first_name="", language="ar").subject,
            "subject_en": render_campaign_email(campaign, first_name="", language="en").subject,
        },
    )


@require_POST
@permission_required_403("campaigns.launch_campaign")
def campaign_unschedule(request, pk):
    campaign = get_object_or_404(Campaign, pk=pk)
    if services.cancel_schedule(campaign, request.user, request=request):
        messages.info(request, _("Schedule cancelled. The campaign is a draft again."))
    return redirect("campaigns:detail", pk=pk)


@require_POST
@permission_required_403("campaigns.retry_messages")
def campaign_retry(request, pk):
    campaign = get_object_or_404(Campaign, pk=pk)
    form = RetryForm(request.POST)
    form.is_valid()
    count = services.retry_failed(
        campaign, request.user, include_unknown=form.cleaned_data.get("include_unknown", False), request=request
    )
    messages.info(request, _("%(count)s message(s) queued again.") % {"count": count})
    return redirect("campaigns:detail", pk=pk)


@permission_required_403("campaigns.view_message")
def message_list(request, pk):
    campaign = get_object_or_404(Campaign, pk=pk)
    qs = campaign.messages.select_related("employee__department")
    status = request.GET.get("status", "")
    if status in Message.Status.values:
        qs = qs.filter(status=status)
    language = request.GET.get("language", "")
    if language in {"ar", "en"}:
        qs = qs.filter(language=language)
    department = request.GET.get("department", "")
    if department.isdigit():
        qs = qs.filter(employee__department_id=int(department))
    q = request.GET.get("q", "").strip()
    if q:
        qs = qs.filter(recipient_email__icontains=q)
    query = request.GET.copy()
    query.pop("page", None)
    page = Paginator(qs, 50).get_page(request.GET.get("page"))
    return render(
        request, "campaigns/message_list.html",
        {
            "campaign": campaign, "page": page, "filters": request.GET, "querystring": query.urlencode(),
            "statuses": Message.Status.choices, "departments": Department.objects.all(),
            "stats": message_stats(campaign),
        },
    )


@permission_required_403("campaigns.verify_email_provider")
def provider_status(request):
    code_form = VerifyCodeForm(request.POST or None if "code" in request.POST else None)
    if request.method == "POST":
        if "send_code" in request.POST:
            try:
                result = services.start_provider_verification(request.user, request=request)
            except services.CampaignError as exc:
                messages.error(request, CAMPAIGN_ERRORS[exc.code]())
            else:
                if result.ok:
                    messages.success(request, _("A 6-digit code was sent to %(email)s. Enter it below.") % {"email": request.user.email})
                else:
                    messages.error(request, _("The provider rejected the message: %(error)s") % {"error": result.error_code})
            return redirect("manage:provider_status")
        if code_form.is_valid():
            if services.confirm_provider_verification(request.user, code_form.cleaned_data["code"], request=request):
                messages.success(request, _("Email provider verified. Real sending is now enabled."))
                return redirect("manage:provider_status")
            messages.error(request, _("The code is wrong or expired."))
    return render(
        request, "campaigns/provider_status.html",
        {
            "test_mode": settings.EMAIL_TEST_MODE,
            "backend": email_service.active_backend(),
            "real_backend": settings.EMAIL_BACKEND,
            "verified": email_service.provider_verified(),
            "from_email": settings.DEFAULT_FROM_EMAIL,
            "rate_limit": settings.EMAIL_RATE_LIMIT,
            "pilot_recipients": settings.EMAIL_PILOT_RECIPIENTS,
            "allow_all_recipients": settings.EMAIL_ALLOW_ALL_RECIPIENTS,
            "code_form": code_form,
        },
    )
