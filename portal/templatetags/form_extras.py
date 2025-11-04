# portal/templatetags/form_extras.py
from django import template

register = template.Library()

@register.filter
def add_class(field, css):
    """
    Применяет CSS-класс к виджету поля формы.
    Пример: {{ form.teacher|add_class:"form-select" }}
    """
    return field.as_widget(attrs={**field.field.widget.attrs, "class": css})
