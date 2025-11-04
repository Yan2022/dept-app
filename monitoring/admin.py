from django.contrib import admin
from .models import Grade, SurveyResponse, ReportAvg, ReportSatisfaction

@admin.register(Grade)
class GradeAdmin(admin.ModelAdmin):
    list_display = ("discipline", "group", "teacher", "student_id", "value", "date", "period")
    list_filter = ("period", "discipline", "group", "teacher", "value")

@admin.register(SurveyResponse)
class SurveyAdmin(admin.ModelAdmin):
    list_display = ("discipline", "group", "teacher", "question_code", "score", "date", "period")
    list_filter = ("period", "discipline", "group", "teacher", "question_code")

admin.site.register(ReportAvg)
admin.site.register(ReportSatisfaction)
