from django.urls import path
from . import views

app_name = "planning"

urlpatterns = [
    # Нагрузка
    path("load/", views.LoadPlanListView.as_view(), name="load_list"),
    path("load/new/", views.LoadPlanCreateView.as_view(), name="load_create"),
    path("load/<int:pk>/edit/", views.LoadPlanUpdateView.as_view(), name="load_edit"),
    path("load/<int:pk>/delete/", views.LoadPlanDeleteView.as_view(), name="load_delete"),

    # Расписание
    path("schedule/", views.schedule_list, name="schedule_list"),
    path("schedule/new/", views.ScheduleCreateView.as_view(), name="schedule_create"),
    path("schedule/<int:pk>/edit/", views.ScheduleUpdateView.as_view(), name="schedule_edit"),
    path("schedule/<int:pk>/delete/", views.ScheduleDeleteView.as_view(), name="schedule_delete"),

    # Экспорт
    path("schedule/export/csv/", views.export_schedule_csv, name="export_schedule_csv"),
    path("schedule/export/xlsx/", views.export_schedule_xlsx, name="export_schedule_xlsx"),
    
    # Экспорт нагрузки
    path("load/export/csv/", views.export_loadplan_csv, name="export_loadplan_csv"),
    path("load/export/xlsx/", views.export_loadplan_xlsx, name="export_loadplan_xlsx"),

]
