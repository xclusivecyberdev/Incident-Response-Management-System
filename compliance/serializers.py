from rest_framework import serializers
from .models import (
    ComplianceFramework, ComplianceRequirement, IncidentCompliance,
    GDPRAssessment, NISTAssessment, ComplianceReport
)

class ComplianceFrameworkSerializer(serializers.ModelSerializer):
    class Meta:
        model = ComplianceFramework
        fields = '__all__'

class ComplianceRequirementSerializer(serializers.ModelSerializer):
    class Meta:
        model = ComplianceRequirement
        fields = '__all__'

class IncidentComplianceSerializer(serializers.ModelSerializer):
    class Meta:
        model = IncidentCompliance
        fields = '__all__'

class GDPRAssessmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = GDPRAssessment
        fields = '__all__'

class NISTAssessmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = NISTAssessment
        fields = '__all__'

class ComplianceReportSerializer(serializers.ModelSerializer):
    class Meta:
        model = ComplianceReport
        fields = '__all__'
