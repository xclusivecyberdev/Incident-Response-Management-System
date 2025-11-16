"""
Serializers for playbooks API.
"""
from rest_framework import serializers
from .models import (
    Playbook, PlaybookStep, PlaybookExecution,
    StepExecution, PlaybookTemplate
)


class PlaybookStepSerializer(serializers.ModelSerializer):
    class Meta:
        model = PlaybookStep
        fields = '__all__'


class PlaybookSerializer(serializers.ModelSerializer):
    steps = PlaybookStepSerializer(many=True, read_only=True)
    success_rate_percent = serializers.SerializerMethodField()

    class Meta:
        model = Playbook
        fields = '__all__'
        read_only_fields = ['execution_count', 'success_count', 'failure_count', 'created_at', 'updated_at']

    def get_success_rate_percent(self, obj):
        return obj.success_rate


class PlaybookExecutionSerializer(serializers.ModelSerializer):
    playbook_name = serializers.CharField(source='playbook.name', read_only=True)
    duration = serializers.SerializerMethodField()
    progress = serializers.SerializerMethodField()

    class Meta:
        model = PlaybookExecution
        fields = '__all__'
        read_only_fields = ['created_at']

    def get_duration(self, obj):
        duration = obj.duration
        return str(duration) if duration else None

    def get_progress(self, obj):
        return obj.progress_percentage


class StepExecutionSerializer(serializers.ModelSerializer):
    step_name = serializers.CharField(source='step.name', read_only=True)
    duration = serializers.SerializerMethodField()

    class Meta:
        model = StepExecution
        fields = '__all__'

    def get_duration(self, obj):
        duration = obj.duration
        return str(duration) if duration else None


class PlaybookTemplateSerializer(serializers.ModelSerializer):
    class Meta:
        model = PlaybookTemplate
        fields = '__all__'
        read_only_fields = ['usage_count', 'created_at']
