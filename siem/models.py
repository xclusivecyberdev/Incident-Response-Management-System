"""
SIEM integration models for connecting with external security tools.
"""
from django.db import models
from django.contrib.auth.models import User
from incidents.models import Incident


class SIEMIntegration(models.Model):
    """
    Configuration for SIEM integrations.
    """
    SIEM_TYPES = [
        ('splunk', 'Splunk'),
        ('elastic', 'Elastic/ELK'),
        ('qradar', 'IBM QRadar'),
        ('sentinel', 'Microsoft Sentinel'),
        ('sumo_logic', 'Sumo Logic'),
        ('arcsight', 'ArcSight'),
        ('logrhythm', 'LogRhythm'),
        ('custom', 'Custom SIEM'),
    ]

    name = models.CharField(max_length=255)
    siem_type = models.CharField(max_length=50, choices=SIEM_TYPES)
    description = models.TextField(blank=True)

    # Connection details
    host = models.CharField(max_length=255)
    port = models.IntegerField(default=443)
    use_ssl = models.BooleanField(default=True)
    api_endpoint = models.CharField(max_length=500, blank=True)

    # Authentication
    auth_type = models.CharField(max_length=50, choices=[
        ('api_key', 'API Key'),
        ('basic', 'Basic Auth'),
        ('oauth', 'OAuth'),
        ('token', 'Bearer Token'),
    ])
    api_key = models.CharField(max_length=500, blank=True)
    username = models.CharField(max_length=255, blank=True)
    password = models.CharField(max_length=500, blank=True)  # Should be encrypted
    token = models.TextField(blank=True)

    # Configuration
    index_pattern = models.CharField(max_length=255, blank=True, help_text="Log index/source pattern")
    query_language = models.CharField(max_length=50, choices=[
        ('spl', 'Splunk SPL'),
        ('kql', 'Kusto Query Language'),
        ('lucene', 'Lucene'),
        ('sql', 'SQL'),
        ('custom', 'Custom'),
    ], blank=True)

    # Features
    supports_realtime = models.BooleanField(default=False)
    supports_alerting = models.BooleanField(default=False)
    supports_correlation = models.BooleanField(default=False)

    # Sync settings
    auto_sync_incidents = models.BooleanField(default=False)
    sync_interval_minutes = models.IntegerField(default=60)
    last_sync_at = models.DateTimeField(null=True, blank=True)

    # Status
    is_active = models.BooleanField(default=True)
    connection_status = models.CharField(max_length=20, choices=[
        ('connected', 'Connected'),
        ('disconnected', 'Disconnected'),
        ('error', 'Error'),
    ], default='disconnected')
    last_error = models.TextField(blank=True)

    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.siem_type})"


class SIEMQuery(models.Model):
    """
    Saved SIEM queries for investigations.
    """
    integration = models.ForeignKey(SIEMIntegration, on_delete=models.CASCADE, related_name='queries')
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)

    # Query details
    query = models.TextField()
    query_type = models.CharField(max_length=50, choices=[
        ('search', 'Search'),
        ('aggregation', 'Aggregation'),
        ('correlation', 'Correlation'),
        ('alert', 'Alert'),
    ])

    # Parameters
    parameters = models.JSONField(default=dict, blank=True, help_text="Query parameters")
    time_range_default = models.CharField(max_length=50, default='-24h')

    # Usage
    category = models.CharField(max_length=100, blank=True)
    tags = models.JSONField(default=list, blank=True)
    execution_count = models.IntegerField(default=0)
    last_executed_at = models.DateTimeField(null=True, blank=True)

    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['name']
        verbose_name_plural = 'SIEM Queries'

    def __str__(self):
        return f"{self.name} - {self.integration.name}"


class SIEMAlert(models.Model):
    """
    Alerts ingested from SIEM systems.
    """
    integration = models.ForeignKey(SIEMIntegration, on_delete=models.CASCADE, related_name='alerts')
    incident = models.ForeignKey(Incident, on_delete=models.SET_NULL, null=True, blank=True, related_name='siem_alerts')

    # Alert details
    alert_id = models.CharField(max_length=255, db_index=True)
    alert_name = models.CharField(max_length=255)
    description = models.TextField(blank=True)

    severity = models.CharField(max_length=20, choices=[
        ('critical', 'Critical'),
        ('high', 'High'),
        ('medium', 'Medium'),
        ('low', 'Low'),
        ('info', 'Informational'),
    ])

    # Source information
    source_system = models.CharField(max_length=255, blank=True)
    source_ip = models.GenericIPAddressField(null=True, blank=True)
    destination_ip = models.GenericIPAddressField(null=True, blank=True)
    affected_assets = models.JSONField(default=list, blank=True)

    # Alert metadata
    alert_type = models.CharField(max_length=100, blank=True)
    category = models.CharField(max_length=100, blank=True)
    raw_data = models.JSONField(default=dict, blank=True)
    indicators = models.JSONField(default=list, blank=True, help_text="IOCs from alert")

    # Status
    status = models.CharField(max_length=20, choices=[
        ('new', 'New'),
        ('investigating', 'Investigating'),
        ('correlated', 'Correlated to Incident'),
        ('false_positive', 'False Positive'),
        ('resolved', 'Resolved'),
        ('ignored', 'Ignored'),
    ], default='new')

    # Timestamps
    alert_timestamp = models.DateTimeField(db_index=True)
    ingested_at = models.DateTimeField(auto_now_add=True)
    acknowledged_at = models.DateTimeField(null=True, blank=True)
    acknowledged_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)

    # Correlation
    correlation_score = models.FloatField(null=True, blank=True, help_text="Correlation confidence score")
    auto_correlated = models.BooleanField(default=False)

    class Meta:
        ordering = ['-alert_timestamp']
        indexes = [
            models.Index(fields=['-alert_timestamp', 'severity']),
            models.Index(fields=['status', 'severity']),
        ]

    def __str__(self):
        return f"{self.alert_name} - {self.alert_timestamp}"


class SIEMQueryExecution(models.Model):
    """
    Track SIEM query executions for incidents.
    """
    incident = models.ForeignKey(Incident, on_delete=models.CASCADE, related_name='siem_query_executions')
    integration = models.ForeignKey(SIEMIntegration, on_delete=models.CASCADE)
    query = models.ForeignKey(SIEMQuery, on_delete=models.SET_NULL, null=True, blank=True)

    # Query details
    query_text = models.TextField()
    time_range = models.CharField(max_length=100)
    parameters = models.JSONField(default=dict, blank=True)

    # Execution
    executed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    executed_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=[
        ('pending', 'Pending'),
        ('running', 'Running'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ], default='pending')

    # Results
    result_count = models.IntegerField(null=True, blank=True)
    results = models.JSONField(default=list, blank=True)
    execution_time_ms = models.IntegerField(null=True, blank=True)

    # Error handling
    error_message = models.TextField(blank=True)

    # Evidence linkage
    saved_as_evidence = models.BooleanField(default=False)
    evidence_id = models.CharField(max_length=100, blank=True)

    class Meta:
        ordering = ['-executed_at']

    def __str__(self):
        return f"{self.incident.incident_id} - Query at {self.executed_at}"


class ThreatIntelligence(models.Model):
    """
    Threat intelligence feeds and indicators.
    """
    # Indicator details
    indicator_type = models.CharField(max_length=50, choices=[
        ('ip', 'IP Address'),
        ('domain', 'Domain'),
        ('url', 'URL'),
        ('hash', 'File Hash'),
        ('email', 'Email Address'),
        ('cve', 'CVE'),
        ('malware', 'Malware Family'),
    ])

    value = models.CharField(max_length=500, db_index=True)
    description = models.TextField(blank=True)

    # Threat classification
    threat_type = models.CharField(max_length=100, blank=True)
    threat_actor = models.CharField(max_length=255, blank=True)
    malware_family = models.CharField(max_length=255, blank=True)

    # Severity and confidence
    severity = models.CharField(max_length=20, choices=[
        ('critical', 'Critical'),
        ('high', 'High'),
        ('medium', 'Medium'),
        ('low', 'Low'),
    ])
    confidence = models.IntegerField(default=50, help_text="Confidence level 0-100")

    # Source
    source = models.CharField(max_length=255)
    source_reliability = models.CharField(max_length=20, choices=[
        ('high', 'High'),
        ('medium', 'Medium'),
        ('low', 'Low'),
    ], default='medium')

    # Temporal
    first_seen = models.DateTimeField()
    last_seen = models.DateTimeField()
    expires_at = models.DateTimeField(null=True, blank=True)

    # Related incidents
    incidents = models.ManyToManyField(Incident, blank=True, related_name='threat_intel')

    # Metadata
    tags = models.JSONField(default=list, blank=True)
    references = models.JSONField(default=list, blank=True, help_text="URLs to threat reports")
    raw_data = models.JSONField(default=dict, blank=True)

    # Status
    is_active = models.BooleanField(default=True)
    is_whitelisted = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-last_seen']
        indexes = [
            models.Index(fields=['indicator_type', 'value']),
            models.Index(fields=['-last_seen', 'severity']),
        ]
        verbose_name_plural = 'Threat Intelligence'

    def __str__(self):
        return f"{self.indicator_type}: {self.value}"
