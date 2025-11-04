# portal/urls.py
from django.urls import path
from . import views
from . import pdf_views

app_name = "portal"

urlpatterns = [
    path("news/", views.news_list, name="news_list"),
    path("news/<int:pk>/", views.news_detail, name="news_detail"),

    path("reports/", views.reports_page, name="reports"),
    path("api/periods/", views.api_periods, name="api_periods"),
    path("api/report_avg/", views.api_report_avg, name="api_report_avg"),
    path("api/report_satisfaction/", views.api_report_satisfaction, name="api_report_satisfaction"),
    path("reports/export/avg/csv/", views.export_report_avg_csv, name="export_report_avg_csv"),
    path("reports/export/sat/csv/", views.export_report_sat_csv, name="export_report_sat_csv"),
    path("reports/export/xlsx/", views.export_reports_combined_xlsx, name="export_reports_combined_xlsx"),
    path("reports/export/pdf/", pdf_views.reports_pdf, name="export_reports_pdf"),

    path("schedule/", views.schedule_public, name="schedule_public"),
    path("schedule/export/csv/", views.export_schedule_public_csv, name="export_schedule_public_csv"),
    path("schedule/export/xlsx/", views.export_schedule_public_xlsx, name="export_schedule_public_xlsx"),
    path("schedule/export/pdf/", pdf_views.schedule_pdf, name="export_schedule_public_pdf"),
]
