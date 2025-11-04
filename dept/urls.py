from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path("planning/", include("planning.urls")),
    path("portal/", include("portal.urls")),  # <-- ДОБАВЬ ЭТУ СТРОКУ
]
