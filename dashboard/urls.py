from django.urls import path
from . import views
from . import api_views

# urlpatterns = [
#     path("", views.dashboard_home, name="dashboard_home"),
#     path("vm/create/", views.create_vm, name="create_vm"),
#     path("vm/<int:vmid>/start/", views.start_vm, name="start_vm"),
#     path("vm/<int:vmid>/stop/", views.stop_vm, name="stop_vm"),
#     path("api/proxmox/", views.get_proxmox, name="get_proxmox"),
# ]

urlpatterns = [
    path('api/vms/', api_views.vm_list, name='vm_list'),
    path('api/vms/create/', api_views.create_vm_api, name='create_vm_api'),
    path('api/vms/<int:vmid>/start/', api_views.start_vm_api, name='start_vm_api'),
    path('api/vms/<int:vmid>/stop/', api_views.stop_vm_api, name='stop_vm_api'),
]