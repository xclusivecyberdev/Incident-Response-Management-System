"""
Serializers for incident management API.
"""
from rest_framework import serializers
from django.contrib.auth.models import User
from .models import (
    Incident, IncidentUpdate, TimelineEvent,
    Stakeholder, IncidentMetric
)


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name']


class IncidentSerializer(serializers.ModelSerializer):
    reporter_detail = UserSerializer(source='reporter', read_only=True)
    assigned_to_detail = UserSerializer(source='assigned_to', read_only=True)
    severity_display = serializers.CharField(source='get_severity_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    category_display = serializers.CharField(source='get_category_display', read_only=True)

    class Meta:
        model = Incident
        fields = '__all__'
        read_only_fields = ['incident_id', 'created_at', 'updated_at']


class IncidentListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for incident lists."""
    severity_display = serializers.CharField(source='get_severity_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    assigned_to_name = serializers.CharField(source='assigned_to.username', read_only=True)

    class Meta:
        model = Incident
        fields = [
            'id', 'incident_id', 'title', 'severity', 'severity_display',
            'status', 'status_display', 'category', 'assigned_to_name',
            'created_at', 'sla_deadline', 'escalated'
        ]


class IncidentUpdateSerializer(serializers.ModelSerializer):
    user_detail = UserSerializer(source='user', read_only=True)

    class Meta:
        model = IncidentUpdate
        fields = '__all__'
        read_only_fields = ['created_at']


class TimelineEventSerializer(serializers.ModelSerializer):
    created_by_detail = UserSerializer(source='created_by', read_only=True)

    class Meta:
        model = TimelineEvent
        fields = '__all__'
        read_only_fields = ['created_at']


class StakeholderSerializer(serializers.ModelSerializer):
    added_by_detail = UserSerializer(source='added_by', read_only=True)

    class Meta:
        model = Stakeholder
        fields = '__all__'
        read_only_fields = ['added_at']


class IncidentMetricSerializer(serializers.ModelSerializer):
    class Meta:
        model = IncidentMetric
        fields = '__all__'
        read_only_fields = ['updated_at']
