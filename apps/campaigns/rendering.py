"""Render campaign emails per recipient language.

Admin-authored text is NEVER evaluated as a Django template (prevents template injection).
Only whitelisted {{variables}} are substituted, and every value is HTML-escaped.
"""

import re
from dataclasses import dataclass
from urllib.parse import urlencode

from django.conf import settings
from django.template.loader import render_to_string
from django.urls import reverse
from django.utils import translation
from django.utils.formats import date_format
from django.utils.html import escape
from django.utils.safestring import mark_safe

ALLOWED_VARIABLES = ("first_name", "course_name", "course_link", "due_date", "company_name")
VARIABLE_RE = re.compile(r"\{\{\s*([a-zA-Z_][a-zA-Z0-9_]*)\s*\}\}")


def unknown_variables(text):
    return sorted({name for name in VARIABLE_RE.findall(text or "") if name not in ALLOWED_VARIABLES})


@dataclass
class RenderedEmail:
    subject: str
    text: str
    html: str
    language: str


def experience_link(language=None):
    """The employee experience (static frontend), opened in the recipient's language when known."""
    base = settings.AWARENESS_FRONTEND_URL
    if language not in ("ar", "en"):
        return base
    return f"{base}{'&' if '?' in base else '?'}{urlencode({'lang': language})}"


def campaign_link(campaign, language=None):
    if campaign.cta_url:
        return campaign.cta_url
    if campaign.experience_id:
        return experience_link(language)
    if campaign.program_id:
        return settings.SITE_URL + reverse("learning:program", args=[campaign.program.slug])
    return ""


def build_variables(campaign, *, first_name, language):
    with translation.override(language):
        due = date_format(campaign.due_date, "j F Y") if campaign.due_date else ""
    course_name = campaign.course_name_ar if language == "ar" else campaign.course_name_en
    if not course_name and campaign.experience_id:
        course_name = campaign.experience.title_for(language)
    if not course_name and campaign.program_id:
        course_name = campaign.program.title_ar if language == "ar" else campaign.program.title_en
    return {
        "first_name": first_name,
        "course_name": course_name,
        "course_link": campaign_link(campaign, language) or experience_link(language),
        "due_date": due,
        "company_name": settings.COMPANY_NAME,
    }


def substitute(text, variables):
    return VARIABLE_RE.sub(lambda m: str(variables.get(m.group(1), m.group(0))), text or "")


def _paragraphs_html(body):
    blocks = [b.strip() for b in re.split(r"\n\s*\n", body.replace("\r\n", "\n")) if b.strip()]
    return [mark_safe("<br>".join(escape(line) for line in block.split("\n"))) for block in blocks]


def render_campaign_email(campaign, *, first_name, language):
    language = language if language in {"ar", "en"} else "ar"
    variables = build_variables(campaign, first_name=first_name, language=language)
    subject_src = campaign.subject_ar if language == "ar" else campaign.subject_en
    body_src = campaign.body_ar if language == "ar" else campaign.body_en
    cta_label = campaign.cta_label_ar if language == "ar" else campaign.cta_label_en

    subject = " ".join(substitute(subject_src, variables).split())  # no header injection via newlines
    body = substitute(body_src, variables)
    cta_url = campaign_link(campaign, language)

    with translation.override(language):
        context = {
            "lang": language,
            "dir": "rtl" if language == "ar" else "ltr",
            "align": "right" if language == "ar" else "left",
            "subject": subject,
            "paragraphs": _paragraphs_html(body),
            "cta_label": cta_label if cta_url else "",
            "cta_url": cta_url,
            "company_name": settings.COMPANY_NAME,
        }
        html = render_to_string("emails/campaign.html", context)
        text = render_to_string("emails/campaign.txt", {**context, "body": body})
    return RenderedEmail(subject=subject, text=text, html=html, language=language)
