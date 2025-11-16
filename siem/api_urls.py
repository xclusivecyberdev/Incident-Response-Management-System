from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'integrations', views.SIEMIntegrationViewSet)
router.register(r'queries', views.SIEMQueryViewSet)
router.register(r'alerts', views.SIEMAlertViewSet)
router.register(r'threat-intel', views.ThreatIntelligenceViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
