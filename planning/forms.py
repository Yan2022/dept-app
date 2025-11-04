from django import forms
from .models import LoadPlan, Schedule, Teacher, Group, Discipline

class LoadPlanForm(forms.ModelForm):
    class Meta:
        model = LoadPlan
        fields = ["teacher", "discipline", "group", "term", "hours_assigned"]

class ScheduleForm(forms.ModelForm):
    class Meta:
        model = Schedule
        fields = ["discipline", "teacher", "group", "weekday", "time_from", "room"]

# Форма фильтра расписания (GET-параметры)
class ScheduleFilterForm(forms.Form):
    teacher = forms.ModelChoiceField(
        queryset=Teacher.objects.all(), required=False, label="Преподаватель")
    group = forms.ModelChoiceField(
        queryset=Group.objects.all(), required=False, label="Группа")
    discipline = forms.ModelChoiceField(
        queryset=Discipline.objects.all(), required=False, label="Дисциплина")
    weekday = forms.ChoiceField(
        choices=[("", "Любой")] + [(str(i), f"День {i}") for i in range(1, 7)],
        required=False, label="День недели")

class LoadPlanFilterForm(forms.Form):
    teacher = forms.ModelChoiceField(
        queryset=Teacher.objects.all(), required=False, label="Преподаватель")
    discipline = forms.ModelChoiceField(
        queryset=Discipline.objects.all(), required=False, label="Дисциплина")
    group = forms.ModelChoiceField(
        queryset=Group.objects.all(), required=False, label="Группа")
    term = forms.CharField(required=False, label="Терм")
