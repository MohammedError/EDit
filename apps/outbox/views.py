"""Postal delivery webhooks (internal network only) and the administrators' email log."""

import base64
import json
import logging
from datetime import timedelta

from django import forms
from django.conf import settings
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Count
from django.http import HttpResponse, JsonResponse
from django.shortcuts import redirect, render
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.utils.translation import gettext as _
from django.utils.translation import gettext_lazy
from django.views.decorators.http import require_POST

from apps.accounts.roles import permission_required_403

from .models import DeliveryEvent, OutboundEmail
from . import email_service, provider, relay
from .service import suppress

logger = logging.getLogger(__name__)
S = OutboundEmail.Status
MAX_WEBHOOK_BODY = 256 * 1024


def _public_key():
    from cryptography.hazmat.primitives import serialization

    raw = (settings.POSTAL_WEBHOOK_PUBLIC_KEY or "").strip()
    if not raw:
        return None
    if not raw.startswith("-----BEGIN"):
        # The bare base64 form, as in the `p=` value of Postal's DKIM record or the key in its web UI.
        body = "".join(raw.split())
        raw = "-----BEGIN PUBLIC KEY-----\n" + "\n".join(body[i:i + 64] for i in range(0, len(body), 64)) + \
              "\n-----END PUBLIC KEY-----\n"
    return serialization.load_pem_public_key(raw.encode())


def signature_valid(body, signature_b64):
    """Postal signs the raw body with its signing key: RSA PKCS#1 v1.5 over SHA-256 (X-Postal-Signature-256)."""
    from cryptography.exceptions import InvalidSignature
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.asymmetric import padding

    if not signature_b64:
        return False
    try:
        key = _public_key()
        if key is None:
            return False
        key.verify(base64.b64decode(signature_b64), body, padding.PKCS1v15(), hashes.SHA256())
    except (InvalidSignature, ValueError, TypeError):
        return False
    return True


def apply_event(event, payload, ref=""):
    """Record one Postal event and move the matching outbox row forward. Returns the row (or None)."""
    message = payload.get("message") or payload.get("original_message") or {}
    message_id = str(message.get("message_id") or "").strip().strip("<>")
    email = None
    if message_id:
        email = OutboundEmail.objects.filter(message_id__in=[f"<{message_id}>", message_id]).first()
    detail = str(payload.get("details") or (payload.get("bounce") or {}).get("subject") or "")[:300]
    if ref and DeliveryEvent.objects.filter(ref=ref).exists():
        return email  # a retried webhook we already recorded
    DeliveryEvent.objects.create(email=email, ref=str(ref)[:64], event=str(event)[:40],
                                 status=str(payload.get("status") or "")[:20], detail=detail)
    if email is None:
        return None
    now = timezone.now()
    rows = OutboundEmail.objects.filter(pk=email.pk)
    if email.provider_id == "" and message.get("id"):
        rows.update(provider_id=f"postal:{message.get('id')}")
    if event == "MessageSent":
        # With POSTAL_RELAY_IS_SANDBOX the "recipient server" is the local test mailbox: the row says so (sandbox).
        rows.exclude(status__in=[S.BOUNCED, S.FAILED]).update(
            status=S.DELIVERED, delivered_at=now, finished_at=now, updated_at=now,
            sandbox=email.sandbox or settings.POSTAL_RELAY_IS_SANDBOX)
    elif event in ("MessageDelayed", "MessageHeld"):
        rows.exclude(status__in=OutboundEmail.FINAL).update(
            status=S.DELAYED, last_error="held" if event == "MessageHeld" else "delayed", last_error_detail=detail,
            updated_at=now)
    elif event == "MessageDeliveryFailed":
        rows.update(status=S.FAILED, last_error="rejected_by_recipient", last_error_detail=detail, finished_at=now,
                    updated_at=now)
        suppress(email, f"Hard failure reported by the mail server: {detail}")
    elif event == "MessageBounced":
        rows.update(status=S.BOUNCED, last_error="bounced", last_error_detail=detail, finished_at=now, updated_at=now)
        suppress(email, f"Bounce received: {detail}")
    return email


@csrf_exempt
@require_POST
def postal_webhook(request):
    if len(request.body) > MAX_WEBHOOK_BODY:
        return HttpResponse(status=413)
    if not settings.POSTAL_WEBHOOK_PUBLIC_KEY:
        return JsonResponse({"error": "webhook_not_configured"}, status=503)
    if not signature_valid(request.body, request.headers.get("X-Postal-Signature-256", "")):
        logger.warning("rejected a Postal webhook with a missing or invalid signature")
        return JsonResponse({"error": "invalid_signature"}, status=403)
    try:
        data = json.loads(request.body.decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        return JsonResponse({"error": "invalid_json"}, status=400)
    if not isinstance(data, dict) or not isinstance(data.get("payload"), dict):
        return JsonResponse({"error": "invalid_payload"}, status=400)
    apply_event(str(data.get("event") or ""), data["payload"], ref=str(data.get("uuid") or ""))
    return JsonResponse({"ok": True})


@permission_required_403("outbox.view_email_log")
def email_log(request):
    qs = OutboundEmail.objects.all()
    status = request.GET.get("status", "")
    kind = request.GET.get("kind", "")
    if status in S.values:
        qs = qs.filter(status=status)
    if kind in OutboundEmail.Kind.values:
        qs = qs.filter(kind=kind)
    since = timezone.now() - timedelta(days=1)
    day = dict(OutboundEmail.objects.filter(created_at__gte=since).values_list("status").annotate(n=Count("id")))
    page = Paginator(qs, 50).get_page(request.GET.get("page"))
    return render(request, "outbox/email_log.html", {
        "page": page, "status": status, "kind": kind, "statuses": S.choices, "kinds": OutboundEmail.Kind.choices,
        "day": day, "day_total": sum(day.values()), "test_mode": settings.EMAIL_TEST_MODE,
        "sending_allowed": email_service.sending_allowed(), "daily_limit": settings.OUTBOX_DAILY_LIMIT,
        "relay_sandbox": settings.POSTAL_RELAY_IS_SANDBOX and not relay.configured(),
        "relay_host": settings.EMAIL_HOST if relay.configured() else "",
    })


class VerifyCodeForm(forms.Form):
    code = forms.CharField(max_length=6, min_length=6, label=gettext_lazy("Verification code"),
                           widget=forms.TextInput(attrs={"inputmode": "numeric", "autocomplete": "one-time-code", "dir": "ltr"}))


@permission_required_403("outbox.verify_email_provider")
def provider_status(request):
    code_form = VerifyCodeForm(request.POST or None if "code" in request.POST else None)
    if request.method == "POST":
        if "send_code" in request.POST:
            try:
                result = provider.start(request.user, request=request)
            except provider.TestModeOn:
                messages.error(request, _("Test mode is on. Turn it off in the server configuration before verifying a real provider."))
            else:
                if result.ok:
                    messages.success(request, _("A 6-digit code was sent to %(email)s. Enter it below.") % {"email": request.user.email})
                else:
                    messages.error(request, _("The provider rejected the message: %(error)s") % {"error": result.error_code})
            return redirect("manage:provider_status")
        if code_form.is_valid():
            if provider.confirm(request.user, code_form.cleaned_data["code"], request=request):
                messages.success(request, _("Email provider verified. Real sending is now enabled."))
                return redirect("manage:provider_status")
            messages.error(request, _("The code is wrong or expired."))
    return render(request, "outbox/provider_status.html", {
        "test_mode": settings.EMAIL_TEST_MODE,
        "verified": email_service.provider_verified(),
        "from_email": settings.DEFAULT_FROM_EMAIL,
        "code_form": code_form,
    })
