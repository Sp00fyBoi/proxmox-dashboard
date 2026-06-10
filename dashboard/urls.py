from django.urls import path
from . import views

urlpatterns = [
    path("", views.dashboard_home, name="dashboard_home"),
    path("vm/create/", views.create_vm, name="create_vm"),
    path("vm/<int:vmid>/start/", views.start_vm, name="start_vm"),
    path("vm/<int:vmid>/stop/", views.stop_vm, name="stop_vm"),
]