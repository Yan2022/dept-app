# создайте пакет templatetags: templates/templatetags/__init__.py (пустой)
# и файл form_extras.py:
from django import template
register = template.Library()

@register.filter
def add_class(field, css):
    return field.as_widget(attrs={"class": css})
