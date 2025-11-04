from django.contrib import admin
from .models import Teacher, Discipline, Group, LoadPlan, Schedule
admin.site.register(Teacher)
admin.site.register(Discipline)
admin.site.register(Group)
admin.site.register(LoadPlan)
admin.site.register(Schedule)
