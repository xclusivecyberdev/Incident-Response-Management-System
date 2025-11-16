from django.contrib import admin
from .models import SIEMIntegration, SIEMQuery, SIEMAlert, SIEMQueryExecution, ThreatIntelligence

@admin.register(SIEMIntegration)
class SIEMIntegrationAdmin(admin.ModelAdmin):
    list_display = ['name', 'siem_type', 'is_active', 'connection_status', 'last_sync_at']
    list_filter = ['siem_type', 'is_active', 'connection_status']

@admin.register(SIEMQuery)
class SIEMQueryAdmin(admin.ModelAdmin):
    list_display = ['name', 'integration', 'query_type', 'execution_count', 'is_active']
    list_filter = ['query_type', 'is_active']

@admin.register(SIEMAlert)
class SIEMAlertAdmin(admin.ModelAdmin):
    list_display = ['alert_name', 'integration', 'severity', 'status', 'alert_timestamp']
    list_filter = ['severity', 'status', 'integration']

@admin.register(ThreatIntelligence)
class ThreatIntelligenceAdmin(admin.ModelAdmin):
    list_display = ['indicator_type', 'value', 'severity', 'confidence', 'first_seen', 'last_seen']
    list_filter = ['indicator_type', 'severity', 'is_active']
