from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'post-incident', views.PostIncidentReportViewSet)
router.register(r'templates', views.ReportTemplateViewSet)
router.register(r'dashboards', views.DashboardViewSet)
router.register(r'metrics', views.MetricSnapshotViewSet)
router.register(r'scheduled', views.ScheduledReportViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
