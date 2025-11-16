from django.contrib import admin
from .models import (
    ComplianceFramework, ComplianceRequirement, IncidentCompliance,
    ComplianceChecklist, GDPRAssessment, NISTAssessment, ComplianceReport
)

@admin.register(ComplianceFramework)
class ComplianceFrameworkAdmin(admin.ModelAdmin):
    list_display = ['name', 'full_name', 'category', 'is_active']
    list_filter = ['category', 'is_active', 'requires_breach_notification']

@admin.register(ComplianceRequirement)
class ComplianceRequirementAdmin(admin.ModelAdmin):
    list_display = ['framework', 'requirement_id', 'title', 'priority']
    list_filter = ['framework', 'priority', 'applies_to_incident_response']

@admin.register(IncidentCompliance)
class IncidentComplianceAdmin(admin.ModelAdmin):
    list_display = ['incident', 'framework', 'status', 'notification_required', 'reviewed_by']
    list_filter = ['framework', 'status', 'notification_required']

@admin.register(GDPRAssessment)
class GDPRAssessmentAdmin(admin.ModelAdmin):
    list_display = ['incident', 'is_personal_data_breach', 'risk_level', 'dpa_notification_required']
    list_filter = ['is_personal_data_breach', 'risk_level', 'dpa_notification_required']

@admin.register(NISTAssessment)
class NISTAssessmentAdmin(admin.ModelAdmin):
    list_display = ['incident', 'functional_impact', 'information_impact', 'recoverability']
    list_filter = ['functional_impact', 'information_impact', 'recoverability']

@admin.register(ComplianceReport)
class ComplianceReportAdmin(admin.ModelAdmin):
    list_display = ['title', 'framework', 'report_type', 'status', 'generated_at']
    list_filter = ['framework', 'report_type', 'status']
