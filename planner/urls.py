
from django.urls import path
from . import views

urlpatterns = [
    path("", views.planner_list, name="planner_list"),
    path("add/", views.session_add, name="session_add"),
    path("<int:pk>/edit/", views.session_edit, name="session_edit"),
    path("<int:pk>/delete/", views.session_delete, name="session_delete"),
]
