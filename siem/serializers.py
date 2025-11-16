from rest_framework import serializers
from .models import SIEMIntegration, SIEMQuery, SIEMAlert, ThreatIntelligence

class SIEMIntegrationSerializer(serializers.ModelSerializer):
    class Meta:
        model = SIEMIntegration
        fields = '__all__'
        extra_kwargs = {'password': {'write_only': True}, 'api_key': {'write_only': True}}

class SIEMQuerySerializer(serializers.ModelSerializer):
    class Meta:
        model = SIEMQuery
        fields = '__all__'

class SIEMAlertSerializer(serializers.ModelSerializer):
    class Meta:
        model = SIEMAlert
        fields = '__all__'

class ThreatIntelligenceSerializer(serializers.ModelSerializer):
    class Meta:
        model = ThreatIntelligence
        fields = '__all__'
