from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from .models import Evidence, ChainOfCustody, EvidenceAnalysis, ForensicImage
from .serializers import (
    EvidenceSerializer, ChainOfCustodySerializer,
    EvidenceAnalysisSerializer, ForensicImageSerializer
)

class EvidenceViewSet(viewsets.ModelViewSet):
    queryset = Evidence.objects.all()
    serializer_class = EvidenceSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['incident', 'evidence_type', 'status', 'legal_hold']

    def perform_create(self, serializer):
        serializer.save(collected_by=self.request.user)

class ChainOfCustodyViewSet(viewsets.ModelViewSet):
    queryset = ChainOfCustody.objects.all()
    serializer_class = ChainOfCustodySerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['evidence']

class EvidenceAnalysisViewSet(viewsets.ModelViewSet):
    queryset = EvidenceAnalysis.objects.all()
    serializer_class = EvidenceAnalysisSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['evidence', 'analysis_type', 'severity']

    def perform_create(self, serializer):
        serializer.save(analyst=self.request.user)

class ForensicImageViewSet(viewsets.ModelViewSet):
    queryset = ForensicImage.objects.all()
    serializer_class = ForensicImageSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['incident', 'image_type', 'verified']
