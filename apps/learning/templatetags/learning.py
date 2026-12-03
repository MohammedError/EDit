import re

from django import template
from django.conf import settings
from django.utils.html import escape
from django.utils.safestring import mark_safe
from django.utils.translation import get_language

register = template.Library()

_TOKEN = re.compile(r"\{\{\s*report_contact\s*\}\}")
_BOLD = re.compile(r"\*\*(.+?)\*\*")


@register.filter
def lesson_text(value):
    """Escape lesson text, then allow **bold** and the {{report_contact}} placeholder (company-configured)."""
    lang = "en" if (get_language() or "ar").startswith("en") else "ar"
    contact = settings.ACADEMY_REPORT_CONTACT_EN if lang == "en" else settings.ACADEMY_REPORT_CONTACT_AR
    html = escape(value or "")
    html = _TOKEN.sub(f"<strong>{escape(contact)}</strong>", html)
    html = _BOLD.sub(r"<strong>\1</strong>", html)
    return mark_safe(html)
