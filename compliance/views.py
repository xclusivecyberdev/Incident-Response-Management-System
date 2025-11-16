from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from .models import (
    ComplianceFramework, ComplianceRequirement, IncidentCompliance,
    GDPRAssessment, NISTAssessment, ComplianceReport
)
from .serializers import (
    ComplianceFrameworkSerializer, ComplianceRequirementSerializer,
    IncidentComplianceSerializer, GDPRAssessmentSerializer,
    NISTAssessmentSerializer, ComplianceReportSerializer
)

class ComplianceFrameworkViewSet(viewsets.ModelViewSet):
    queryset = ComplianceFramework.objects.all()
    serializer_class = ComplianceFrameworkSerializer
    permission_classes = [IsAuthenticated]

class IncidentComplianceViewSet(viewsets.ModelViewSet):
    queryset = IncidentCompliance.objects.all()
    serializer_class = IncidentComplianceSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['incident', 'framework', 'status']

class GDPRAssessmentViewSet(viewsets.ModelViewSet):
    queryset = GDPRAssessment.objects.all()
    serializer_class = GDPRAssessmentSerializer
    permission_classes = [IsAuthenticated]

class NISTAssessmentViewSet(viewsets.ModelViewSet):
    queryset = NISTAssessment.objects.all()
    serializer_class = NISTAssessmentSerializer
    permission_classes = [IsAuthenticated]

class ComplianceReportViewSet(viewsets.ModelViewSet):
    queryset = ComplianceReport.objects.all()
    serializer_class = ComplianceReportSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['framework', 'report_type', 'status']
