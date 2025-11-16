"""
API URL configuration for IRMS project.
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter

# Create a router and register our viewsets with it
router = DefaultRouter()

urlpatterns = [
    path('', include(router.urls)),
    path('incidents/', include('incidents.api_urls')),
    path('playbooks/', include('playbooks.api_urls')),
    path('evidence/', include('evidence.api_urls')),
    path('notifications/', include('notifications.api_urls')),
    path('compliance/', include('compliance.api_urls')),
    path('siem/', include('siem.api_urls')),
    path('reports/', include('reports.api_urls')),
    path('auth/', include('rest_framework.urls')),
]
