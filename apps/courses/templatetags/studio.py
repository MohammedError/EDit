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
