# portal/pdf_views.py
from django.http import HttpResponse, Http404
from django.template.loader import render_to_string
from django.utils.timezone import now
from django.conf import settings
from monitoring.models import ReportAvg, ReportSatisfaction

# Вспомогательная функция: сначала WeasyPrint, иначе wkhtmltopdf
def _render_pdf_from_html(html: str, base_url: str) -> bytes:
    # Попытка через WeasyPrint (если все зависимости есть)
    try:
        from weasyprint import HTML
        return HTML(string=html, base_url=base_url).write_pdf()
    except Exception:
        # Фолбэк на wkhtmltopdf через pdfkit (на Windows это самый простой вариант)
        import pdfkit
        wk_cmd = getattr(settings, "WKHTMLTOPDF_CMD", None)
        config = pdfkit.configuration(wkhtmltopdf=wk_cmd) if wk_cmd else None
        options = {
            "encoding": "UTF-8",
            "page-size": "A4",
            "margin-top": "14mm",
            "margin-right": "14mm",
            "margin-bottom": "14mm",
            "margin-left": "14mm",
            # Можно добавить '--enable-local-file-access' если будут локальные css/img
        }
        return pdfkit.from_string(html, False, options=options, configuration=config)

# ---------- Расписание ----------
from .forms import ScheduleFilterForm
from planning.models import Schedule

def schedule_pdf(request):
    form = ScheduleFilterForm(request.GET or None)
    qs = Schedule.objects.select_related('teacher', 'group', 'discipline').order_by('weekday', 'time_from')
    if form.is_valid():
        t = form.cleaned_data.get('teacher')
        g = form.cleaned_data.get('group')
        d = form.cleaned_data.get('discipline')
        w = form.cleaned_data.get('weekday')
        if t: qs = qs.filter(teacher=t)
        if g: qs = qs.filter(group=g)
        if d: qs = qs.filter(discipline=d)
        if w is not None: qs = qs.filter(weekday=w)

    html = render_to_string('portal/schedule_public_print.html', {
        'items': qs,
        'form': form,
        'generated_at': now(),
    })
    pdf_bytes = _render_pdf_from_html(html, base_url=request.build_absolute_uri('/'))
    resp = HttpResponse(pdf_bytes, content_type='application/pdf')
    resp['Content-Disposition'] = 'attachment; filename="schedule.pdf"'
    return resp

# ---------- Отчёты ----------
from monitoring.models import ReportAvg, ReportSatisfaction

def reports_pdf(request):
    period = request.GET.get('period')

    if not period:
        # берем самый свежий период из имеющихся отчётов
        period = (
            ReportAvg.objects
            .values_list('period', flat=True)
            .distinct()
            .order_by('-period')
            .first()
        )
        if not period:
            # данных в monitoring_* ещё нет
            raise Http404("Период не задан и нет данных для определения последнего периода. "
                          "Запусти: python manage.py seed_monitoring_demo --period 2025-1")

    avg_qs = ReportAvg.objects.select_related('discipline').filter(period=period).order_by('discipline__name')
    sat_qs = ReportSatisfaction.objects.select_related('discipline').filter(period=period).order_by('discipline__name')

    sat_map = {s.discipline_id: s for s in sat_qs}
    rows = []
    for a in avg_qs:
        sat = sat_map.get(a.discipline_id)
        rows.append({
            'discipline': a.discipline.name,
            'avg_grade': float(a.avg_grade),
            'n': a.n,
            'sat_index': float(sat.index_value) if sat else None,
        })

    html = render_to_string('portal/reports_print.html', {
        'period': period,
        'rows': rows,
        'generated_at': now(),
    })
    pdf_bytes = _render_pdf_from_html(html, base_url=request.build_absolute_uri('/'))
    resp = HttpResponse(pdf_bytes, content_type='application/pdf')
    resp['Content-Disposition'] = f'attachment; filename="reports_{period}.pdf"'
    return resp
