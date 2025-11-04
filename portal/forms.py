# portal/forms.py
from django import forms
from planning.models import Teacher, Group, Discipline, Schedule
import re

PERIOD_RE = re.compile(r"^\d{4}-\d+$")

WEEKDAY_MAP = getattr(Schedule, "WEEKDAY_MAP", {
    1: "Пн", 2: "Вт", 3: "Ср", 4: "Чт", 5: "Пт", 6: "Сб", 7: "Вс"
})

class ScheduleFilterForm(forms.Form):
    teacher = forms.ModelChoiceField(
        queryset=Teacher.objects.order_by('fio'), required=False, label='Преподаватель'
    )
    group = forms.ModelChoiceField(
        queryset=Group.objects.order_by('code'), required=False, label='Группа'
    )
    discipline = forms.ModelChoiceField(
        queryset=Discipline.objects.order_by('name'), required=False, label='Дисциплина'
    )
    weekday = forms.ChoiceField(
        choices=[('', '— все —')] + [(k, v) for k, v in WEEKDAY_MAP.items()],
        required=False, label='День недели'
    )

    def clean_weekday(self):
        v = self.cleaned_data.get('weekday')
        return int(v) if str(v).isdigit() else None

class ReportPeriodForm(forms.Form):
    period = forms.CharField(
        required=False,
        label="Период",
        widget=forms.TextInput(attrs={
            "placeholder": "Напр.: 2025-1",
            "class": "form-control",
            "list": "periods-list",  # привяжем к <datalist>
        })
    )

    def clean_period(self):
        value = (self.cleaned_data.get("period") or "").strip()
        if not value:
            return ""  # пусто — возьмём последний доступный
        if not PERIOD_RE.match(value):
            raise forms.ValidationError("Формат периода: YYYY-N, например 2025-1.")
        return value