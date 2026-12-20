from django import template
from django.utils.translation import get_language

from ..strings import strings

register = template.Library()


@register.simple_tag
def studio_strings():
    """The Studio's copy in the visitor's language, for pages whose view belongs to another app (sign-in)."""
    return strings(get_language())
