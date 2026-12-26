from django import template
from django.utils.safestring import mark_safe
from django.utils.translation import get_language

from ..strings import strings

register = template.Library()


@register.simple_tag
def studio_strings():
    """The Studio's copy in the visitor's language, for pages whose view belongs to another app (sign-in)."""
    return strings(get_language())


@register.filter
def titled(items):
    """The sources of a lesson that have a title: the ones worth listing (an empty list hides the section)."""
    return [item for item in (items or []) if isinstance(item, dict) and str(item.get("title") or "").strip()]


@register.simple_tag
def password_rules():
    """The password rules the server checks (apps/accounts/passwords.py), for the page to tick off as they are met."""
    from apps.accounts import passwords

    return passwords.for_page()


@register.simple_tag
def artwork(name, progress=1, live=False):
    """An artwork painted to `progress`, inline so that it can go on being painted."""
    from apps.courses import covers

    return mark_safe(covers.svg(covers.known(name) or covers.NAMES[0], float(progress), live))


@register.filter
def ring_gap(score):
    """The part of the ring of completion left open for a score out of 100 (the ring's path length is 100)."""
    try:
        return max(0, min(100, 100 - int(score)))
    except (TypeError, ValueError):
        return 0


@register.filter
def cut_words(value):
    """Words of a string, for a short fixed list written in a template."""
    return str(value).split()


@register.filter
def as_lines(value):
    """Text written as one sentence per line, each line its own unit: without punctuation, a sentence that ends and a
    line that only wraps must look different, so each sentence is set apart with a hanging indent (learn.css .ln)."""
    from django.utils.html import conditional_escape, format_html_join

    lines = [line.strip() for line in str(value or "").split("\n") if line.strip()]
    return format_html_join("", '<span class="ln">{}</span>', ((conditional_escape(line),) for line in lines))
