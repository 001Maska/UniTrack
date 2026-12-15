from django.contrib import admin
from django.urls import include, path

from dashboard.views import home

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", home, name="home"),
    path("accounts/", include("accounts.urls")),
    path("courses/", include("courses.urls")),
    path("assignments/", include("assignments.urls")),
    path("planner/", include("planner.urls")),
    path("grades/", include("grades.urls")),
]