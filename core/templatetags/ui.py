from django import template
from django.urls import reverse, NoReverseMatch

register = template.Library()


@register.simple_tag(takes_context=True)
def url_safe(context, name, *args, **kwargs):
    """Comme {% url %} mais retourne '' si name est vide ou introuvable."""
    if not name:
        return ''
    try:
        return reverse(name, args=args, kwargs=kwargs)
    except NoReverseMatch:
        return ''