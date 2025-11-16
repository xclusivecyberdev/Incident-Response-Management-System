"""
API URL configuration for incidents app.
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'incidents', views.IncidentViewSet)
router.register(r'updates', views.IncidentUpdateViewSet)
router.register(r'timeline-events', views.TimelineEventViewSet)
router.register(r'stakeholders', views.StakeholderViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
