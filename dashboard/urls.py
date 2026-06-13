# pyrefly: ignore [missing-import]
from django.urls import path, include
# pyrefly: ignore [missing-import]
from rest_framework.routers import DefaultRouter
from .views import VirtualMachineViewSet

# Initialize DRF Router
router = DefaultRouter()
router.register(r'vms', VirtualMachineViewSet, basename='vm')

urlpatterns = [
    path('api/', include(router.urls)),
]