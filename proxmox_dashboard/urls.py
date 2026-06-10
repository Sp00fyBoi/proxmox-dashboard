from django.contrib import admin
from django.urls import path, include   # make sure include is imported

urlpatterns = [
    path("", include("dashboard.urls")),   # root URL goes to dashboard app
    path("admin/", admin.site.urls),
]