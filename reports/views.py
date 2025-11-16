from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from .models import PostIncidentReport, ReportTemplate, Dashboard, MetricSnapshot, ScheduledReport
from .serializers import (
    PostIncidentReportSerializer, ReportTemplateSerializer,
    DashboardSerializer, MetricSnapshotSerializer, ScheduledReportSerializer
)

class PostIncidentReportViewSet(viewsets.ModelViewSet):
    queryset = PostIncidentReport.objects.all()
    serializer_class = PostIncidentReportSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['incident', 'status']

class ReportTemplateViewSet(viewsets.ModelViewSet):
    queryset = ReportTemplate.objects.all()
    serializer_class = ReportTemplateSerializer
    permission_classes = [IsAuthenticated]

class DashboardViewSet(viewsets.ModelViewSet):
    queryset = Dashboard.objects.all()
    serializer_class = DashboardSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['dashboard_type', 'is_public']

class MetricSnapshotViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = MetricSnapshot.objects.all()
    serializer_class = MetricSnapshotSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['snapshot_type', 'snapshot_date']

class ScheduledReportViewSet(viewsets.ModelViewSet):
    queryset = ScheduledReport.objects.all()
    serializer_class = ScheduledReportSerializer
    permission_classes = [IsAuthenticated]
