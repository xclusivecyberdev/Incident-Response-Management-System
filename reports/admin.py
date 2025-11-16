from django.contrib import admin
from .models import PostIncidentReport, ReportTemplate, Dashboard, MetricSnapshot, ScheduledReport

@admin.register(PostIncidentReport)
class PostIncidentReportAdmin(admin.ModelAdmin):
    list_display = ['incident', 'title', 'status', 'report_date', 'author']
    list_filter = ['status', 'report_date']

@admin.register(ReportTemplate)
class ReportTemplateAdmin(admin.ModelAdmin):
    list_display = ['name', 'template_type', 'is_active', 'is_default']
    list_filter = ['template_type', 'is_active']

@admin.register(Dashboard)
class DashboardAdmin(admin.ModelAdmin):
    list_display = ['name', 'dashboard_type', 'owner', 'is_public', 'is_active']
    list_filter = ['dashboard_type', 'is_public', 'is_active']

@admin.register(MetricSnapshot)
class MetricSnapshotAdmin(admin.ModelAdmin):
    list_display = ['snapshot_date', 'snapshot_type', 'total_incidents', 'open_incidents', 'sla_compliance_rate']
    list_filter = ['snapshot_type', 'snapshot_date']

@admin.register(ScheduledReport)
class ScheduledReportAdmin(admin.ModelAdmin):
    list_display = ['name', 'report_type', 'frequency', 'is_active', 'last_run_at', 'next_run_at']
    list_filter = ['report_type', 'frequency', 'is_active']
