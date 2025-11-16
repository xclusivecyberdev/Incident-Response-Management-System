from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'frameworks', views.ComplianceFrameworkViewSet)
router.register(r'incident-compliance', views.IncidentComplianceViewSet)
router.register(r'gdpr-assessments', views.GDPRAssessmentViewSet)
router.register(r'nist-assessments', views.NISTAssessmentViewSet)
router.register(r'reports', views.ComplianceReportViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
