from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.contrib import messages
from django.http import HttpResponse
from django.db.models import Q
from .forms import LoadPlanForm, ScheduleForm, ScheduleFilterForm, LoadPlanFilterForm

import csv
import io
import pandas as pd  # для XLSX

from .models import LoadPlan, Schedule
from .forms import LoadPlanForm, ScheduleForm, ScheduleFilterForm

# ---------- Нагрузка ----------

class LoadPlanListView(ListView):
    model = LoadPlan
    template_name = "planning/loadplan_list.html"
    context_object_name = "items"
    paginate_by = 20

    def get_queryset(self):
        qs = super().get_queryset().select_related("teacher", "discipline", "group")
        # простые фильтры по GET
        teacher = self.request.GET.get("teacher")
        discipline = self.request.GET.get("discipline")
        group = self.request.GET.get("group")
        term = self.request.GET.get("term")
        if teacher:
            qs = qs.filter(teacher_id=teacher)
        if discipline:
            qs = qs.filter(discipline_id=discipline)
        if group:
            qs = qs.filter(group_id=group)
        if term:
            qs = qs.filter(term=term)
        return qs.order_by("term", "teacher__fio", "discipline__name", "group__code")

class LoadPlanCreateView(CreateView):
    model = LoadPlan
    form_class = LoadPlanForm
    template_name = "planning/loadplan_form.html"
    success_url = reverse_lazy("planning:load_list")

    def form_valid(self, form):
        messages.success(self.request, "Запись нагрузки создана.")
        return super().form_valid(form)

class LoadPlanUpdateView(UpdateView):
    model = LoadPlan
    form_class = LoadPlanForm
    template_name = "planning/loadplan_form.html"
    success_url = reverse_lazy("planning:load_list")

    def form_valid(self, form):
        messages.success(self.request, "Запись нагрузки обновлена.")
        return super().form_valid(form)

class LoadPlanDeleteView(DeleteView):
    model = LoadPlan
    template_name = "planning/confirm_delete.html"
    success_url = reverse_lazy("planning:load_list")

    def delete(self, request, *args, **kwargs):
        messages.success(self.request, "Запись нагрузки удалена.")
        return super().delete(request, *args, **kwargs)

def export_loadplan_csv(request):
    qs = LoadPlan.objects.select_related("teacher","discipline","group")
    teacher = request.GET.get("teacher")
    discipline = request.GET.get("discipline")
    group = request.GET.get("group")
    term = request.GET.get("term")
    if teacher: qs = qs.filter(teacher_id=teacher)
    if discipline: qs = qs.filter(discipline_id=discipline)
    if group: qs = qs.filter(group_id=group)
    if term: qs = qs.filter(term=term)

    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="loadplan.csv"'
    writer = csv.writer(response)
    writer.writerow(["Терм","Преподаватель","Дисциплина","Группа","Часы"])
    for r in qs.order_by("term","teacher__fio","discipline__name","group__code"):
        writer.writerow([r.term, r.teacher.fio, r.discipline.name, r.group.code, r.hours_assigned])
    return response

def export_loadplan_xlsx(request):
    qs = LoadPlan.objects.select_related("teacher","discipline","group")
    teacher = request.GET.get("teacher")
    discipline = request.GET.get("discipline")
    group = request.GET.get("group")
    term = request.GET.get("term")
    if teacher: qs = qs.filter(teacher_id=teacher)
    if discipline: qs = qs.filter(discipline_id=discipline)
    if group: qs = qs.filter(group_id=group)
    if term: qs = qs.filter(term=term)

    data = []
    for r in qs.order_by("term","teacher__fio","discipline__name","group__code"):
        data.append({
            "Терм": r.term,
            "Преподаватель": r.teacher.fio,
            "Дисциплина": r.discipline.name,
            "Группа": r.group.code,
            "Часы": r.hours_assigned,
        })

    df = pd.DataFrame(data)
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Нагрузка")
    output.seek(0)

    response = HttpResponse(
        output.read(),
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    response["Content-Disposition"] = 'attachment; filename="loadplan.xlsx"'
    return response

class LoadPlanListView(ListView):
    model = LoadPlan
    template_name = "planning/loadplan_list.html"
    context_object_name = "items"
    paginate_by = 20

    def get_queryset(self):
        qs = super().get_queryset().select_related("teacher", "discipline", "group")
        teacher = self.request.GET.get("teacher")
        discipline = self.request.GET.get("discipline")
        group = self.request.GET.get("group")
        term = self.request.GET.get("term")
        if teacher:
            qs = qs.filter(teacher_id=teacher)
        if discipline:
            qs = qs.filter(discipline_id=discipline)
        if group:
            qs = qs.filter(group_id=group)
        if term:
            qs = qs.filter(term=term)
        return qs.order_by("term", "teacher__fio", "discipline__name", "group__code")

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["filter_form"] = LoadPlanFilterForm(self.request.GET or None)
        return ctx
        
# ---------- Расписание ----------

def schedule_list(request):
    qs = Schedule.objects.select_related("teacher", "discipline", "group").order_by(
        "weekday", "time_from", "teacher__fio"
    )

    form = ScheduleFilterForm(request.GET or None)
    if form.is_valid():
        teacher = form.cleaned_data.get("teacher")
        group = form.cleaned_data.get("group")
        discipline = form.cleaned_data.get("discipline")
        weekday = form.cleaned_data.get("weekday")
        if teacher:
            qs = qs.filter(teacher=teacher)
        if group:
            qs = qs.filter(group=group)
        if discipline:
            qs = qs.filter(discipline=discipline)
        if weekday:
            qs = qs.filter(weekday=int(weekday))

    return render(request, "planning/schedule_list.html", {"items": qs, "form": form})

class ScheduleCreateView(CreateView):
    model = Schedule
    form_class = ScheduleForm
    template_name = "planning/schedule_form.html"
    success_url = reverse_lazy("planning:schedule_list")

    def form_valid(self, form):
        messages.success(self.request, "Пара в расписании добавлена.")
        return super().form_valid(form)

class ScheduleUpdateView(UpdateView):
    model = Schedule
    form_class = ScheduleForm
    template_name = "planning/schedule_form.html"
    success_url = reverse_lazy("planning:schedule_list")

    def form_valid(self, form):
        messages.success(self.request, "Пара в расписании обновлена.")
        return super().form_valid(form)

class ScheduleDeleteView(DeleteView):
    model = Schedule
    template_name = "planning/confirm_delete.html"
    success_url = reverse_lazy("planning:schedule_list")

    def delete(self, request, *args, **kwargs):
        messages.success(self.request, "Пара в расписании удалена.")
        return super().delete(request, *args, **kwargs)

# ---------- Экспорт ----------

def export_schedule_csv(request):
    # применяем те же фильтры, что и в списке
    qs = Schedule.objects.select_related("teacher", "discipline", "group")
    teacher = request.GET.get("teacher")
    group = request.GET.get("group")
    discipline = request.GET.get("discipline")
    weekday = request.GET.get("weekday")
    if teacher:
        qs = qs.filter(teacher_id=teacher)
    if group:
        qs = qs.filter(group_id=group)
    if discipline:
        qs = qs.filter(discipline_id=discipline)
    if weekday:
        qs = qs.filter(weekday=int(weekday))

    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="schedule.csv"'
    writer = csv.writer(response)
    writer.writerow(["Группа", "Преподаватель", "Дисциплина", "День", "Время", "Аудитория"])
    for r in qs.order_by("weekday", "time_from", "group__code"):
        writer.writerow([
            r.group.code, r.teacher.fio, r.discipline.name, r.weekday, r.time_from.strftime("%H:%M"), r.room
        ])
    return response

def export_schedule_xlsx(request):
    qs = Schedule.objects.select_related("teacher", "discipline", "group")
    teacher = request.GET.get("teacher")
    group = request.GET.get("group")
    discipline = request.GET.get("discipline")
    weekday = request.GET.get("weekday")
    if teacher:
        qs = qs.filter(teacher_id=teacher)
    if group:
        qs = qs.filter(group_id=group)
    if discipline:
        qs = qs.filter(discipline_id=discipline)
    if weekday:
        qs = qs.filter(weekday=int(weekday))

    data = []
    for r in qs.order_by("weekday", "time_from", "group__code"):
        data.append({
            "Группа": r.group.code,
            "Преподаватель": r.teacher.fio,
            "Дисциплина": r.discipline.name,
            "День": r.weekday,
            "Время": r.time_from.strftime("%H:%M"),
            "Аудитория": r.room,
        })

    df = pd.DataFrame(data)
    # отдать как файл
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Расписание")
    output.seek(0)

    response = HttpResponse(
        output.read(),
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    response["Content-Disposition"] = 'attachment; filename="schedule.xlsx"'
    return response
