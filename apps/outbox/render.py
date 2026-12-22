"""Turn an outbox row into a finished message (subject, preheader, HTML, plain text and attachments).

Everything is rendered at send time from the database: the sign-in code is re-derived from its nonce, links are
signed at that moment, and nothing secret is ever stored in the outbox row.
"""

import re
from dataclasses import dataclass, field
from urllib.parse import urlsplit

from django.conf import settings
from django.template.loader import render_to_string
from django.utils import timezone

from apps.campaigns.rendering import RenderedEmail

from . import copy
from .models import OutboundEmail

CERTIFICATE_LINK_DAYS = 7
PLACEHOLDER = re.compile(r"\{[a-z_]+\}")

MONTHS = {
    "ar": ["يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو", "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر",
           "ديسمبر"],
    "en": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
           "November", "December"],
}


class Cancel(Exception):
    """The message is no longer worth sending (for example its code was replaced or used)."""


@dataclass
class Message:
    rendered: RenderedEmail
    preheader: str
    attachments: list = field(default_factory=list)  # (filename, bytes, mimetype)
    inline: list = field(default_factory=list)  # (content id, PNG bytes) shown inside the message


def format_date(value, language):
    value = timezone.localtime(value) if timezone.is_aware(value) else value
    return f"{value.day} {MONTHS[language][value.month - 1]} {value.year}"


def site_label():
    parts = urlsplit(settings.AWARENESS_FRONTEND_URL)
    return (parts.netloc + parts.path).rstrip("/")


def verify_label():
    parts = urlsplit(settings.CERTIFICATE_VERIFY_BASE_URL)
    return (parts.netloc + parts.path).rstrip("/")


def _first_name(name):
    return (name or "").split()[0] if (name or "").strip() else ""


def _fill(value, values):
    if isinstance(value, list):
        return [_fill(item, values) for item in value]
    return value.format(**values) if value else value


def _code_context(email):
    from apps.awareness import auth

    record = email.code
    if record is None or not record.is_usable:
        raise Cancel("code_not_usable")
    minutes = int(auth.CODE_TTL.total_seconds() // 60)
    return {"minutes": minutes}, {"code": auth.derive_code(record.nonce)}


def _certificate(email):
    from apps.awareness.models import AwarenessCertificate

    cert = email.certificate
    if cert is None or cert.status != AwarenessCertificate.Status.VALID:
        raise Cancel("certificate_not_valid")
    return cert


ACADEMY_KINDS = {OutboundEmail.Kind(k) for k in (
    "course_invite", "course_assigned", "course_reminder", "course_continue", "course_result", "course_passed", "notice", "broadcast")}


def build(email: OutboundEmail) -> Message:
    if email.kind in ACADEMY_KINDS:
        from apps.courses import mail

        return mail.build(email)
    language = email.language
    entry = copy.COPY[email.kind][language]
    values = {"site": site_label(), "verify_page": verify_label()}
    extras = {}
    facts = []
    button = None
    attachments = []

    if email.kind in (OutboundEmail.Kind.VERIFY_CODE, OutboundEmail.Kind.SIGNIN_CODE):
        more, extras = _code_context(email)
        values.update(more)
    elif email.kind == OutboundEmail.Kind.WELCOME:
        name = ""
        if email.person_id:
            participation = email.person.awareness_participations.order_by("-started_at").first()
            name = participation.display_name if participation else email.person.full_name
        values["first_name"] = _first_name(name)
        button = (entry["button"], settings.AWARENESS_FRONTEND_URL)
    else:
        from apps.awareness.certificate_pdf import render_certificate
        from apps.awareness.links import download_url

        cert = _certificate(email)
        hours = settings.CERTIFICATE_LINK_TTL_HOURS if email.kind == OutboundEmail.Kind.CERTIFICATE_LINK \
            else CERTIFICATE_LINK_DAYS * 24
        values.update({
            "cert_id": cert.public_id, "first_name": _first_name(cert.holder_name),
            "issued_on": format_date(cert.issued_at, language), "correct": cert.correct_count, "total": cert.total,
            "pdf_language": copy.PDF_LANGUAGE[language][language], "link_days": CERTIFICATE_LINK_DAYS,
            "hours": hours,
        })
        if email.kind == OutboundEmail.Kind.CERTIFICATE_REISSUED:
            old = cert.replaces if hasattr(cert, "replaces") else None
            values["old_id"] = old.public_id if old else ""
        labels = copy.FACT_LABELS[language]
        facts = [(labels["certificate"], cert.public_id), (labels["holder"], cert.holder_name),
                 (labels["issued"], values["issued_on"])]
        button = (entry["button"], download_url(cert.public_id, hours))
        if email.kind != OutboundEmail.Kind.CERTIFICATE_LINK:
            attachments.append((f"certificate-{cert.public_id}-{language}.pdf", render_certificate(cert, language),
                                "application/pdf"))

    heading = entry["heading"]
    if "{first_name}" in heading and not values.get("first_name"):
        heading = entry.get("heading_anon") or heading.replace(" يا {first_name}", "").replace(
            ", {first_name}", "").replace(" {first_name}", "")
    subject = " ".join(_fill(entry["subject"], values).split())
    lead = _fill(entry.get("lead", []), values)
    if email.options.get("resend") and email.kind in (OutboundEmail.Kind.VERIFY_CODE, OutboundEmail.Kind.SIGNIN_CODE):
        subject = copy.RESEND_PREFIX[language] + subject
        lead = lead + [copy.RESEND_NOTE[language]]
    context = {
        "lang": language,
        "dir": "rtl" if language == "ar" else "ltr",
        "align": "right" if language == "ar" else "left",
        "brand": copy.PRODUCT[language],
        "experience": copy.EXPERIENCE[language],
        "subject": subject,
        "preheader": _fill(entry["preheader"], values),
        "heading": _fill(heading, values),
        "lead": lead,
        "code": extras.get("code", ""),
        "code_note": _fill(entry.get("code_note", ""), values),
        "facts": facts,
        "button": button,
        "after": _fill(entry.get("after", []), values),
        "closing": _fill(entry.get("closing", []), values),
        "footer": _fill(copy.FOOTER[language], values),
        "credit": copy.CREDIT[language],
        "organisation": copy.ORGANISATION,
        "site_url": settings.AWARENESS_FRONTEND_URL,
    }
    html = render_to_string("emails/outbox/message.html", context)
    text = render_to_string("emails/outbox/message.txt", context)
    leftover = PLACEHOLDER.findall(subject + html + text)
    if leftover:
        raise ValueError(f"unfilled placeholders {sorted(set(leftover))} in {email.kind}/{language}")
    return Message(RenderedEmail(subject, text.strip() + "\n", html, language), context["preheader"], attachments)
