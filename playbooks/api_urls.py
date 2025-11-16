"""API URL configuration for playbooks app."""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'playbooks', views.PlaybookViewSet)
router.register(r'executions', views.PlaybookExecutionViewSet)
router.register(r'templates', views.PlaybookTemplateViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
