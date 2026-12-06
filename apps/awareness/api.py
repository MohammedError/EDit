"""JSON API for the employee frontend (GitHub Pages) — `/api/v1/`.

Cross-site by design: the frontend and the API are on different sites, so there are no cookies. Authentication is
a short-lived bearer token in the Authorization header; CORS allows only the exact origins in API_ALLOWED_ORIGINS.
Responses are never cached. Errors are `{"error": "<stable_code>"}` and the frontend words them for people.
"""

import json
import logging
from functools import wraps

from django.conf import settings
from django.db import transaction
from django.http import HttpResponse, JsonResponse
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt

from apps.core import audit, ratelimit

from . import auth, content, links, services
from .certificate_pdf import render_certificate, to_png
from .models import AwarenessCertificate, public_id_candidates
from .validators import InvalidInput, clean_email, clean_name

logger = logging.getLogger(__name__)
MAX_BODY = 4096
ANSWERS_PER_SESSION = ratelimit.Limit(120, 600)


def _json(payload, status=200, **headers):
    response = JsonResponse(payload, status=status, json_dumps_params={"ensure_ascii": False})
    response["Cache-Control"] = "no-store"
    for name, value in headers.items():
        response[name.replace("_", "-")] = value
    return response


def error(code, status=400, **extra):
    headers = {}
    if extra.get("retry_after"):
        headers["Retry_After"] = str(extra["retry_after"])
    return _json({"error": code, **extra}, status=status, **headers)


def endpoint(methods, *, authenticated=False):
    def decorator(view):
        @csrf_exempt  # no ambient credentials: the API never reads cookies
        @wraps(view)
        def wrapper(request, *args, **kwargs):
            if request.method not in methods:
                return error("method_not_allowed", 405)
            request.json = {}
            if request.method == "POST":
                if len(request.body) > MAX_BODY:
                    return error("payload_too_large", 413)
                if request.body:
                    try:
                        request.json = json.loads(request.body.decode("utf-8"))
                    except (ValueError, UnicodeDecodeError):
                        return error("invalid_json")
                    if not isinstance(request.json, dict):
                        return error("invalid_json")
            request.awareness_session = None
            if authenticated:
                session = auth.authenticate(request)
                if session is None:
                    return error("unauthorized", 401)
                request.awareness_session = session
            try:
                return view(request, *args, **kwargs)
            except services.JourneyError as exc:
                return error(exc.code, exc.status)
            except content.ContentError:
                logger.exception("awareness content is invalid")
                return error("unavailable", 503)

        return wrapper

    return decorator


# ---- Public --------------------------------------------------------------------------------------------------


@endpoint({"GET"})
def config(request):
    data = content.load()
    return _json({
        "experience": {
            "slug": data["slug"], "version": data["version"], "title": data["title"],
            "open": services.current_experience().is_open,
        },
        "report_contact": {"ar": content.report_contact("ar"), "en": content.report_contact("en")},
        "report_channel": settings.AWARENESS_REPORT_CHANNEL,
        "code_ttl_seconds": int(auth.CODE_TTL.total_seconds()),
        "resend_after_seconds": auth.RESEND_COOLDOWN,
        "open_registration": settings.AWARENESS_OPEN_REGISTRATION,
        "brand": {"ar": settings.BRAND_NAME_AR, "en": settings.BRAND_NAME_EN},
        "email_delivery": email_delivery_mode(),
    })


def email_delivery_mode():
    """What happens to a code email right now, so the site can say so honestly:
    "live" (a verified real provider), "sandbox" (a local test mailbox: nobody receives it) or "off"."""
    from apps.campaigns import email_service
    from apps.outbox import relay

    if settings.EMAIL_TEST_MODE:
        return "sandbox"
    if settings.POSTAL_RELAY_IS_SANDBOX and not relay.configured():
        return "sandbox"
    return "live" if email_service.provider_verified() else "off"


@endpoint({"GET"})
def health(request):
    return _json({"status": "ok"})


@endpoint({"POST"})
def request_code(request):
    body = request.json
    try:
        email = clean_email(body.get("email"))
        # The name is optional here: a new person gives it after confirming their address, a returning one already
        # has it. It is only required before the certificate is issued.
        name = clean_name(body.get("name")) if str(body.get("name") or "").strip() else ""
    except InvalidInput as exc:
        return error(exc.code)
    language = body.get("language") if body.get("language") in ("ar", "en") else "ar"
    result = auth.request_code(email=email, name=name, language=language, request=request)
    if not result.accepted:
        return error("rate_limited", 429, retry_after=result.retry_after)
    # Identical for every address, known or new; the email itself is queued in the outbox inside request_code.
    return _json({
        "status": "sent_if_eligible",
        "expires_in": int(auth.CODE_TTL.total_seconds()),
        "resend_after": auth.RESEND_COOLDOWN,
    }, status=202)


@endpoint({"POST"})
def verify_code(request):
    body = request.json
    try:
        email = clean_email(body.get("email"))
    except InvalidInput as exc:
        return error(exc.code)
    result = auth.verify_code(email=email, code=body.get("code"), request=request)
    if not result.ok:
        if result.error == "rate_limited":
            return error("rate_limited", 429, retry_after=result.retry_after)
        if result.error == "too_many_attempts":
            return error("too_many_attempts", 400, attempts_left=0)
        return error("invalid_code", 400, attempts_left=result.attempts_left)
    session = result.session
    return _json({
        "token": result.token,
        "expires_at": session.expires_at.isoformat(),
        "state": services.journey_state(session.participation),
    })


@endpoint({"GET"})
def verify_certificate(request, public_id):
    retry = ratelimit.hit(f"awareness:verify-cert:ip:{audit.client_ip(request) or 'unknown'}", ratelimit.Limit(settings.AWARENESS_CERTIFICATE_LOOKUPS_PER_IP_10MIN, 600))
    if retry:
        return error("rate_limited", 429, retry_after=retry)
    candidates = public_id_candidates(public_id)
    cert = None
    if candidates:
        cert = AwarenessCertificate.objects.select_related("replaced_by").filter(public_id__in=candidates).first()
    if cert is None:
        response = _json({"status": "not_found"}, status=404)
    else:
        payload = {
            "status": cert.status,
            "certificate": {
                "id": cert.public_id,
                "holder_name": cert.holder_name,
                "title": {"ar": cert.experience_title_ar, "en": cert.experience_title_en},
                "completed_on": services.certificate_state(cert)["completed_on"],
                "issuer": {"ar": settings.BRAND_NAME_AR, "en": settings.BRAND_NAME_EN},
            },
        }
        if not cert.is_valid:
            payload["revoked_on"] = timezone.localtime(cert.revoked_at).date().isoformat() if cert.revoked_at else None
            payload["replaced_by"] = cert.replaced_by.public_id if cert.replaced_by_id else None
        response = _json(payload)
    response["X-Robots-Tag"] = "noindex, nofollow"
    return response


# ---- Authenticated (bearer) ----------------------------------------------------------------------------------


@endpoint({"GET", "POST"}, authenticated=True)
def me(request):
    participation = request.awareness_session.participation
    if request.method == "POST":
        name = request.json.get("name")
        if name is not None:
            try:
                name = clean_name(name)
            except InvalidInput as exc:
                return error(exc.code)
        services.update_profile(participation, name=name, language=request.json.get("language"))
    return _json(services.journey_state(participation))


@endpoint({"POST"}, authenticated=True)
def logout(request):
    auth.revoke(request.awareness_session)
    return HttpResponse(status=204)


@endpoint({"POST"}, authenticated=True)
def progress(request):
    scene = request.json.get("scene")
    if not isinstance(scene, str):
        return error("unknown_scene")
    participation = services.mark_scene(request.awareness_session.participation, scene)
    return _json(services.journey_state(participation))


@endpoint({"POST"}, authenticated=True)
def answer(request):
    session = request.awareness_session
    retry = ratelimit.hit(f"awareness:answers:{session.pk}", ANSWERS_PER_SESSION)
    if retry:
        return error("rate_limited", 429, retry_after=retry)
    question, option = request.json.get("question"), request.json.get("option")
    if not isinstance(question, str) or not isinstance(option, str):
        return error("unknown_question")
    return _json(services.answer(session.participation, question, option))


@endpoint({"POST"}, authenticated=True)
def submit(request):
    participation = request.awareness_session.participation
    result = services.submit(participation, request=request)
    participation.refresh_from_db()
    return _json({**result, "state": services.journey_state(participation)})


def _own_certificate(request):
    cert = services.certificate_for(request.awareness_session.participation)
    if cert is None:
        raise services.JourneyError("no_certificate", 404)
    return cert


@endpoint({"GET"}, authenticated=True)
def certificate(request):
    return _json({"certificate": services.certificate_state(_own_certificate(request))})


def _language(request, cert):
    lang = request.GET.get("lang")
    return lang if lang in ("ar", "en") else cert.language


@endpoint({"GET"}, authenticated=True)
def certificate_pdf(request):
    cert = _own_certificate(request)
    lang = _language(request, cert)
    response = HttpResponse(render_certificate(cert, lang), content_type="application/pdf")
    response["Content-Disposition"] = f'attachment; filename="certificate-{cert.public_id}-{lang}.pdf"'
    response["Cache-Control"] = "no-store"
    return response


@endpoint({"GET"}, authenticated=True)
def certificate_preview(request):
    cert = _own_certificate(request)
    lang = _language(request, cert)
    response = HttpResponse(to_png(render_certificate(cert, lang), width=1400), content_type="image/png")
    response["Cache-Control"] = "no-store"
    return response


# ---- Certificate retrieval from another device ---------------------------------------------------------------

LINK_PER_EMAIL = ratelimit.Limit(3, 3600)


@endpoint({"POST"})
def certificate_link(request):
    """Email a time-limited download link to the holder of a valid certificate. The answer is the same whether or
    not the address has a certificate, so it reveals nothing."""
    try:
        email = clean_email(request.json.get("email"))
    except InvalidInput as exc:
        return error(exc.code)
    language = request.json.get("language") if request.json.get("language") in ("ar", "en") else "ar"
    ip = audit.client_ip(request) or "unknown"
    retry = ratelimit.hit(f"awareness:certlink:ip:{ip}", auth.request_per_ip()) or ratelimit.hit(
        f"awareness:certlink:email:{ratelimit.digest(email, 'awareness-email')}", LINK_PER_EMAIL)
    if retry:
        return error("rate_limited", 429, retry_after=retry)
    employee = auth.eligible_employee(email)
    cert = None
    if employee is not None and employee.email_verified_at is not None:
        cert = (AwarenessCertificate.objects.filter(participation__employee=employee,
                                                    status=AwarenessCertificate.Status.VALID)
                .order_by("-issued_at").first())
    if cert is not None:
        from apps.outbox import service as outbox
        from apps.outbox.models import OutboundEmail

        window = timezone.now().strftime("%Y%m%d%H") + f"-{timezone.now().minute // 10}"
        with transaction.atomic():
            outbox.enqueue(OutboundEmail.Kind.CERTIFICATE_LINK, to_email=employee.email, language=language,
                           idempotency_key=f"certlink:{cert.pk}:{window}", person=employee, certificate=cert)
        audit.record("awareness.certificate_link_requested", request=request, target=employee,
                     details={"certificate": cert.public_id})
    return _json({"status": "sent_if_eligible", "valid_hours": settings.CERTIFICATE_LINK_TTL_HOURS}, status=202)


def _certificate_from_link(request):
    public_id, problem = links.read_token(request.json.get("token"))
    if problem:
        raise services.JourneyError(f"link_{problem}", 410 if problem == "expired" else 404)
    cert = AwarenessCertificate.objects.select_related("replaced_by").filter(public_id=public_id).first()
    if cert is None:
        raise services.JourneyError("link_invalid", 404)
    if not cert.is_valid:
        raise services.JourneyError("certificate_withdrawn", 410)
    return cert


@endpoint({"POST"})
def certificate_by_link(request):
    retry = ratelimit.hit(f"awareness:bylink:ip:{audit.client_ip(request) or 'unknown'}",
                          ratelimit.Limit(settings.AWARENESS_CERTIFICATE_LOOKUPS_PER_IP_10MIN, 600))
    if retry:
        return error("rate_limited", 429, retry_after=retry)
    return _json({"certificate": services.certificate_state(_certificate_from_link(request))})


@endpoint({"POST"})
def certificate_by_link_pdf(request):
    retry = ratelimit.hit(f"awareness:bylink:ip:{audit.client_ip(request) or 'unknown'}",
                          ratelimit.Limit(settings.AWARENESS_CERTIFICATE_LOOKUPS_PER_IP_10MIN, 600))
    if retry:
        return error("rate_limited", 429, retry_after=retry)
    cert = _certificate_from_link(request)
    lang = request.json.get("lang") if request.json.get("lang") in ("ar", "en") else cert.language
    response = HttpResponse(render_certificate(cert, lang), content_type="application/pdf")
    response["Content-Disposition"] = f'attachment; filename="certificate-{cert.public_id}-{lang}.pdf"'
    response["Cache-Control"] = "no-store"
    return response
