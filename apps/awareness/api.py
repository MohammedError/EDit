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

from . import auth, content, services, tasks
from .certificate_pdf import render_certificate, to_png
from .models import AwarenessCertificate, normalise_public_id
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
    })


@endpoint({"GET"})
def health(request):
    return _json({"status": "ok"})


@endpoint({"POST"})
def request_code(request):
    body = request.json
    try:
        email = clean_email(body.get("email"))
        name = clean_name(body.get("name"))
    except InvalidInput as exc:
        return error(exc.code)
    language = body.get("language") if body.get("language") in ("ar", "en") else "ar"
    result = auth.request_code(email=email, name=name, language=language, request=request)
    if not result.accepted:
        return error("rate_limited", 429, retry_after=result.retry_after)
    if result.code is not None:
        code_id = result.code.pk
        transaction.on_commit(lambda: tasks.send_code_email.delay(code_id))
    # Identical for every address, on the roster or not.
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
    normalised = normalise_public_id(public_id)
    cert = None
    if normalised:
        cert = AwarenessCertificate.objects.select_related("replaced_by").filter(public_id=normalised).first()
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
                "issuer": settings.COMPANY_NAME,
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
