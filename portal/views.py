from datetime import datetime
import csv
from io import BytesIO

from django.http import HttpResponse, JsonResponse, Http404
from django.shortcuts import render, get_object_or_404
from django.utils.timezone import now

# Портал: страницы и экспорты
from monitoring.models import ReportAvg, ReportSatisfaction
# Публичное расписание и его фильтры/экспорты
from planning.models import Schedule
from .forms import ScheduleFilterForm

# --- Новости (минимум, если у вас есть модель News) ---
try:
    from portal.models import News
except Exception:
    News = None


# ==========================
# Новости (публичные)
# ==========================
def news_list(request):
    if News is None:
        return render(request, "portal/news_list.html", {"items": [], "no_model": True})
    items = News.objects.order_by("-created_at")
    return render(request, "portal/news_list.html", {"items": items})


def news_detail(request, pk: int):
    if News is None:
        raise Http404("Модель News не подключена")
    item = get_object_or_404(News, pk=pk)
    return render(request, "portal/news_detail.html", {"item": item})


# ==========================
# Публичное расписание
# ==========================
def schedule_public(request):
    form = ScheduleFilterForm(request.GET or None)
    qs = (
        Schedule.objects.select_related("teacher", "group", "discipline")
        .order_by("weekday", "time_from")
    )
    if form.is_valid():
        t = form.cleaned_data.get("teacher")
        g = form.cleaned_data.get("group")
        d = form.cleaned_data.get("discipline")
        w = form.cleaned_data.get("weekday")
        if t:
            qs = qs.filter(teacher=t)
        if g:
            qs = qs.filter(group=g)
        if d:
            qs = qs.filter(discipline=d)
        if w is not None:
            qs = qs.filter(weekday=w)

    return render(
        request,
        "portal/schedule_public.html",
        {
            "form": form,
            "items": qs,
            "generated_at": now(),
        },
    )


def export_schedule_public_csv(request):
    form = ScheduleFilterForm(request.GET or None)
    qs = (
        Schedule.objects.select_related("teacher", "group", "discipline")
        .order_by("weekday", "time_from")
    )
    if form.is_valid():
        t = form.cleaned_data.get("teacher")
        g = form.cleaned_data.get("group")
        d = form.cleaned_data.get("discipline")
        w = form.cleaned_data.get("weekday")
        if t:
            qs = qs.filter(teacher=t)
        if g:
            qs = qs.filter(group=g)
        if d:
            qs = qs.filter(discipline=d)
        if w is not None:
            qs = qs.filter(weekday=w)

    resp = HttpResponse(content_type="text/csv; charset=utf-8")
    resp["Content-Disposition"] = 'attachment; filename="schedule.csv"'
    writer = csv.writer(resp, delimiter=";")
    writer.writerow(["День", "Время с", "Время до", "Аудитория", "Группа", "Дисциплина", "Преподаватель"])
    for s in qs:
        writer.writerow(
            [
                s.get_weekday_display(),
                s.time_from,
                s.time_to,
                s.room,
                s.group.code,
                s.discipline.name,
                s.teacher.fio,
            ]
        )
    return resp


def export_schedule_public_xlsx(request):
    # формируем без pandas — через openpyxl (установлен в requirements)
    try:
        from openpyxl import Workbook
    except Exception as e:
        raise Http404(f"openpyxl не установлен: {e}")

    form = ScheduleFilterForm(request.GET or None)
    qs = (
        Schedule.objects.select_related("teacher", "group", "discipline")
        .order_by("weekday", "time_from")
    )
    if form.is_valid():
        t = form.cleaned_data.get("teacher")
        g = form.cleaned_data.get("group")
        d = form.cleaned_data.get("discipline")
        w = form.cleaned_data.get("weekday")
        if t:
            qs = qs.filter(teacher=t)
        if g:
            qs = qs.filter(group=g)
        if d:
            qs = qs.filter(discipline=d)
        if w is not None:
            qs = qs.filter(weekday=w)

    wb = Workbook()
    ws = wb.active
    ws.title = "Расписание"
    ws.append(["День", "Время с", "Время до", "Аудитория", "Группа", "Дисциплина", "Преподаватель"])
    for s in qs:
        ws.append(
            [
                s.get_weekday_display(),
                str(s.time_from),
                str(s.time_to),
                s.room,
                s.group.code,
                s.discipline.name,
                s.teacher.fio,
            ]
        )

    buf = BytesIO()
    wb.save(buf)
    buf.seek(0)
    resp = HttpResponse(
        buf.getvalue(),
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
    resp["Content-Disposition"] = 'attachment; filename="schedule.xlsx"'
    return resp


# ==========================
# Отчёты (публичная страница)
# ==========================
def reports_page(request):
    from .forms import ReportPeriodForm
    # все доступные периоды
    all_periods = list(
        ReportAvg.objects.values_list("period", flat=True).distinct().order_by("-period")
    )

    form = ReportPeriodForm(request.GET or None)
    if form.is_valid():
        period = form.cleaned_data["period"]
    else:
        period = ""

    # если период не задан — возьмём последний доступный
    if not period:
        period = all_periods[0] if all_periods else ""

    avg_qs = ReportAvg.objects.select_related("discipline")
    sat_qs = ReportSatisfaction.objects.select_related("discipline")
    if period:
        avg_qs = avg_qs.filter(period=period)
        sat_qs = sat_qs.filter(period=period)

    sat_map = {s.discipline_id: s for s in sat_qs}
    rows = []
    for a in avg_qs.order_by("discipline__name"):
        sat = sat_map.get(a.discipline_id)
        rows.append(
            {
                "discipline": a.discipline.name,
                "avg_grade": float(a.avg_grade),
                "n": a.n,
                "sat_index": float(sat.index_value) if sat else None,
            }
        )

    return render(
        request,
        "portal/reports.html",
        {
            "period": period,
            "rows": rows,
            "generated_at": now(),
            "form": form,
            "all_periods": all_periods,
        },
    )



# ==========================
# API для графиков (Chart.js)
# ==========================
def api_report_avg(request):
    period = request.GET.get("period")
    qs = ReportAvg.objects.select_related("discipline")
    if period:
        qs = qs.filter(period=period)
    data = [
        {
            "discipline": r.discipline.name,
            "avg_grade": float(r.avg_grade),
            "n": r.n,
        }
        for r in qs.order_by("discipline__name")
    ]
    return JsonResponse(data, safe=False)


def api_report_satisfaction(request):
    period = request.GET.get("period")
    qs = ReportSatisfaction.objects.select_related("discipline")
    if period:
        qs = qs.filter(period=period)
    data = [
        {
            "discipline": r.discipline.name,
            "index_value": float(r.index_value),
        }
        for r in qs.order_by("discipline__name")
    ]
    return JsonResponse(data, safe=False)

def api_periods(request):
    """
    Вернёт список доступных period (строк вида 'YYYY-N'), отсортированный по убыванию.
    """
    periods = list(
        ReportAvg.objects.values_list("period", flat=True).distinct().order_by("-period")
    )
    return JsonResponse(periods, safe=False)
    
# ==========================
# Экспорт отчётов (CSV/XLSX)
# ==========================
def export_report_avg_csv(request):
    period = request.GET.get("period")
    qs = ReportAvg.objects.select_related("discipline")
    if period:
        qs = qs.filter(period=period)

    resp = HttpResponse(content_type="text/csv; charset=utf-8")
    resp["Content-Disposition"] = f'attachment; filename="report_avg_{period or "all"}.csv"'
    w = csv.writer(resp, delimiter=";")
    w.writerow(["Период", "Дисциплина", "Средний балл", "N"])
    for r in qs.order_by("discipline__name"):
        w.writerow([r.period, r.discipline.name, float(r.avg_grade), r.n])
    return resp


def export_report_sat_csv(request):
    period = request.GET.get("period")
    qs = ReportSatisfaction.objects.select_related("discipline")
    if period:
        qs = qs.filter(period=period)

    resp = HttpResponse(content_type="text/csv; charset=utf-8")
    resp["Content-Disposition"] = f'attachment; filename="report_sat_{period or "all"}.csv"'
    w = csv.writer(resp, delimiter=";")
    w.writerow(["Период", "Дисциплина", "Индекс удовлетворённости"])
    for r in qs.order_by("discipline__name"):
        w.writerow([r.period, r.discipline.name, float(r.index_value)])
    return resp


def export_reports_combined_xlsx(request):
    period = request.GET.get("period")

    try:
        from openpyxl import Workbook
    except Exception as e:
        raise Http404(f"openpyxl не установлен: {e}")

    avg_qs = ReportAvg.objects.select_related("discipline")
    sat_qs = ReportSatisfaction.objects.select_related("discipline")
    if period:
        avg_qs = avg_qs.filter(period=period)
        sat_qs = sat_qs.filter(period=period)

    wb = Workbook()

    # Лист 1 — средние
    ws1 = wb.active
    ws1.title = "Средние"
    ws1.append(["Период", "Дисциплина", "Средний балл", "N"])
    for r in avg_qs.order_by("discipline__name"):
        ws1.append([r.period, r.discipline.name, float(r.avg_grade), r.n])

    # Лист 2 — удовлетворённость
    ws2 = wb.create_sheet("Удовлетворённость")
    ws2.append(["Период", "Дисциплина", "Индекс удовлетворённости"])
    for r in sat_qs.order_by("discipline__name"):
        ws2.append([r.period, r.discipline.name, float(r.index_value)])

    buf = BytesIO()
    wb.save(buf)
    buf.seek(0)
    fname = f"reports_{(period or 'all').replace('/', '-')}.xlsx"
    resp = HttpResponse(
        buf.getvalue(),
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
    resp["Content-Disposition"] = f'attachment; filename="{fname}"'
    return resp
