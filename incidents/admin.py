"""
Admin interface for incident management.
"""
from django.contrib import admin
from django.utils.html import format_html
from .models import (
    Incident, IncidentUpdate, TimelineEvent,
    Stakeholder, IncidentMetric
)


@admin.register(Incident)
class IncidentAdmin(admin.ModelAdmin):
    list_display = ['incident_id', 'title', 'severity_badge', 'status_badge', 'category', 'assigned_to', 'created_at']
    list_filter = ['severity', 'status', 'category', 'created_at', 'escalated']
    search_fields = ['incident_id', 'title', 'description', 'source_ip']
    readonly_fields = ['incident_id', 'created_at', 'updated_at']
    date_hierarchy = 'created_at'

    fieldsets = (
        ('Basic Information', {
            'fields': ('incident_id', 'title', 'description', 'category', 'severity', 'status')
        }),
        ('Assignment', {
            'fields': ('reporter', 'assigned_to', 'incident_commander', 'team_members')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at', 'detected_at', 'reported_at', 'assigned_at', 'closed_at')
        }),
        ('SLA & Escalation', {
            'fields': ('sla_deadline', 'escalated', 'escalation_level')
        }),
        ('Impact Assessment', {
            'fields': ('affected_systems', 'affected_users_count', 'data_classification', 'business_impact', 'estimated_loss')
        }),
        ('Technical Details', {
            'fields': ('source_ip', 'source_country', 'attack_vectors', 'indicators_of_compromise')
        }),
        ('Compliance', {
            'fields': ('requires_notification', 'notification_deadline', 'regulatory_requirements')
        }),
        ('Analysis', {
            'fields': ('root_cause', 'lessons_learned', 'tags')
        }),
    )

    def severity_badge(self, obj):
        colors = {
            'critical': 'red',
            'high': 'orange',
            'medium': 'yellow',
            'low': 'green',
        }
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; border-radius: 3px;">{}</span>',
            colors.get(obj.severity, 'gray'),
            obj.get_severity_display()
        )
    severity_badge.short_description = 'Severity'

    def status_badge(self, obj):
        colors = {
            'new': 'blue',
            'assigned': 'cyan',
            'investigating': 'purple',
            'containment': 'orange',
            'closed': 'green',
        }
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; border-radius: 3px;">{}</span>',
            colors.get(obj.status, 'gray'),
            obj.get_status_display()
        )
    status_badge.short_description = 'Status'


@admin.register(IncidentUpdate)
class IncidentUpdateAdmin(admin.ModelAdmin):
    list_display = ['incident', 'update_type', 'user', 'created_at', 'is_internal']
    list_filter = ['update_type', 'is_internal', 'created_at']
    search_fields = ['incident__incident_id', 'content']
    readonly_fields = ['created_at']


@admin.register(TimelineEvent)
class TimelineEventAdmin(admin.ModelAdmin):
    list_display = ['incident', 'event_time', 'event_type', 'severity', 'created_by']
    list_filter = ['event_type', 'severity', 'event_time']
    search_fields = ['incident__incident_id', 'description', 'source']
    readonly_fields = ['created_at']
    date_hierarchy = 'event_time'


@admin.register(Stakeholder)
class StakeholderAdmin(admin.ModelAdmin):
    list_display = ['name', 'stakeholder_type', 'email', 'incident', 'notified_at']
    list_filter = ['stakeholder_type', 'notification_preference', 'notify_on_status_change']
    search_fields = ['name', 'email', 'organization', 'incident__incident_id']


@admin.register(IncidentMetric)
class IncidentMetricAdmin(admin.ModelAdmin):
    list_display = ['incident', 'sla_met', 'evidence_count', 'timeline_event_count']
    list_filter = ['sla_met', 'notification_required', 'notification_completed']
    readonly_fields = ['updated_at']
