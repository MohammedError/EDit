"""Showing stored technical values to people without punctuation: dates and times in words, record codes and details
as plain words. Nothing here changes what is stored; it only changes how it reads on the page."""

import re

from django import template
from django.utils import timezone, translation
from django.utils.formats import date_format

register = template.Library()


@register.filter
def moment(value):
    """22 December 2026 at 14 05, in the reader language. Empty for no value."""
    if not value:
        return ""
    local = timezone.localtime(value) if timezone.is_aware(value) else value
    day = date_format(local, "j F Y")
    if translation.get_language() == "ar":
        return f"{day} الساعة {local.hour} و{local.minute:02d}"
    return f"{day} at {local.hour} {local.minute:02d}"


@register.filter
def words(value):
    """A code, a masked address or a stored detail as plain words: every run of symbols becomes one space."""
    if value in (None, ""):
        return ""
    if isinstance(value, dict):
        value = " ".join(f"{k} {words(v)}" for k, v in value.items())
    elif isinstance(value, (list, tuple)):
        value = " ".join(words(v) for v in value)
    return " ".join(re.sub(r"[\W_]+", " ", str(value)).split())


@register.filter
def percent(value):
    """75 بالمئة or 75 percent."""
    if value in (None, ""):
        return ""
    return f"{value} بالمئة" if translation.get_language() == "ar" else f"{value} percent"
