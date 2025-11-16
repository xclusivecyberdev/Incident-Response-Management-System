from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from .models import SIEMIntegration, SIEMQuery, SIEMAlert, ThreatIntelligence
from .serializers import (
    SIEMIntegrationSerializer, SIEMQuerySerializer,
    SIEMAlertSerializer, ThreatIntelligenceSerializer
)

class SIEMIntegrationViewSet(viewsets.ModelViewSet):
    queryset = SIEMIntegration.objects.all()
    serializer_class = SIEMIntegrationSerializer
    permission_classes = [IsAuthenticated]

class SIEMQueryViewSet(viewsets.ModelViewSet):
    queryset = SIEMQuery.objects.all()
    serializer_class = SIEMQuerySerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['integration', 'query_type']

class SIEMAlertViewSet(viewsets.ModelViewSet):
    queryset = SIEMAlert.objects.all()
    serializer_class = SIEMAlertSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['integration', 'severity', 'status']

class ThreatIntelligenceViewSet(viewsets.ModelViewSet):
    queryset = ThreatIntelligence.objects.all()
    serializer_class = ThreatIntelligenceSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['indicator_type', 'severity', 'is_active']
