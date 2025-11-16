from rest_framework import serializers
from .models import PostIncidentReport, ReportTemplate, Dashboard, MetricSnapshot, ScheduledReport

class PostIncidentReportSerializer(serializers.ModelSerializer):
    class Meta:
        model = PostIncidentReport
        fields = '__all__'

class ReportTemplateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReportTemplate
        fields = '__all__'

class DashboardSerializer(serializers.ModelSerializer):
    class Meta:
        model = Dashboard
        fields = '__all__'

class MetricSnapshotSerializer(serializers.ModelSerializer):
    class Meta:
        model = MetricSnapshot
        fields = '__all__'

class ScheduledReportSerializer(serializers.ModelSerializer):
    class Meta:
        model = ScheduledReport
        fields = '__all__'
