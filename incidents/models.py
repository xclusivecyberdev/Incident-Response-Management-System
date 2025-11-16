"""
Incident models for the IRMS system.
"""
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator


class Incident(models.Model):
    """
    Main incident model for tracking security incidents.
    """
    SEVERITY_CHOICES = [
        ('critical', 'Critical'),
        ('high', 'High'),
        ('medium', 'Medium'),
        ('low', 'Low'),
    ]

    STATUS_CHOICES = [
        ('new', 'New'),
        ('assigned', 'Assigned'),
        ('investigating', 'Investigating'),
        ('containment', 'Containment'),
        ('eradication', 'Eradication'),
        ('recovery', 'Recovery'),
        ('post_incident', 'Post-Incident Review'),
        ('closed', 'Closed'),
    ]

    CATEGORY_CHOICES = [
        ('malware', 'Malware'),
        ('phishing', 'Phishing'),
        ('data_breach', 'Data Breach'),
        ('unauthorized_access', 'Unauthorized Access'),
        ('ddos', 'DDoS Attack'),
        ('insider_threat', 'Insider Threat'),
        ('ransomware', 'Ransomware'),
        ('web_attack', 'Web Application Attack'),
        ('network_intrusion', 'Network Intrusion'),
        ('credential_theft', 'Credential Theft'),
        ('social_engineering', 'Social Engineering'),
        ('other', 'Other'),
    ]

    # Basic Information
    incident_id = models.CharField(max_length=50, unique=True, db_index=True)
    title = models.CharField(max_length=255)
    description = models.TextField()
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES)
    severity = models.CharField(max_length=20, choices=SEVERITY_CHOICES, db_index=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='new', db_index=True)

    # Assignment & Ownership
    reporter = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='reported_incidents')
    assigned_to = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_incidents')
    incident_commander = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='commanded_incidents')
    team_members = models.ManyToManyField(User, blank=True, related_name='team_incidents')

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)
    detected_at = models.DateTimeField(default=timezone.now)
    reported_at = models.DateTimeField(default=timezone.now)
    assigned_at = models.DateTimeField(null=True, blank=True)
    closed_at = models.DateTimeField(null=True, blank=True)

    # SLA & Escalation
    sla_deadline = models.DateTimeField(null=True, blank=True)
    escalated = models.BooleanField(default=False)
    escalation_level = models.IntegerField(default=0)

    # Impact Assessment
    affected_systems = models.TextField(blank=True, help_text="List of affected systems")
    affected_users_count = models.IntegerField(default=0, validators=[MinValueValidator(0)])
    data_classification = models.CharField(max_length=50, choices=[
        ('public', 'Public'),
        ('internal', 'Internal'),
        ('confidential', 'Confidential'),
        ('restricted', 'Restricted'),
    ], default='internal')
    business_impact = models.TextField(blank=True)
    estimated_loss = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)

    # Technical Details
    source_ip = models.GenericIPAddressField(null=True, blank=True)
    source_country = models.CharField(max_length=100, blank=True)
    attack_vectors = models.TextField(blank=True)
    indicators_of_compromise = models.TextField(blank=True, help_text="IOCs - IPs, domains, hashes, etc.")

    # Compliance & Legal
    requires_notification = models.BooleanField(default=False)
    notification_deadline = models.DateTimeField(null=True, blank=True)
    regulatory_requirements = models.JSONField(default=list, blank=True)

    # Root Cause
    root_cause = models.TextField(blank=True)
    lessons_learned = models.TextField(blank=True)

    # Metrics
    time_to_detect = models.DurationField(null=True, blank=True)
    time_to_contain = models.DurationField(null=True, blank=True)
    time_to_resolve = models.DurationField(null=True, blank=True)

    # Additional fields
    tags = models.JSONField(default=list, blank=True)
    external_ticket_id = models.CharField(max_length=100, blank=True, help_text="External ticketing system reference")

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['-created_at', 'severity']),
            models.Index(fields=['status', 'severity']),
        ]
        permissions = [
            ("can_escalate_incident", "Can escalate incidents"),
            ("can_close_incident", "Can close incidents"),
            ("can_assign_incident", "Can assign incidents"),
        ]

    def __str__(self):
        return f"{self.incident_id} - {self.title}"

    def save(self, *args, **kwargs):
        # Generate incident ID if not set
        if not self.incident_id:
            from datetime import datetime
            timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
            self.incident_id = f"INC-{timestamp}"

        # Calculate SLA deadline if not set
        if not self.sla_deadline and self.severity:
            from datetime import timedelta
            from django.conf import settings

            sla_hours = {
                'critical': settings.IRMS_SETTINGS['INCIDENT_SLA_CRITICAL'],
                'high': settings.IRMS_SETTINGS['INCIDENT_SLA_HIGH'],
                'medium': settings.IRMS_SETTINGS['INCIDENT_SLA_MEDIUM'],
                'low': settings.IRMS_SETTINGS['INCIDENT_SLA_LOW'],
            }
            self.sla_deadline = self.created_at + timedelta(hours=sla_hours.get(self.severity, 24))

        super().save(*args, **kwargs)


class IncidentUpdate(models.Model):
    """
    Model for tracking updates/comments on an incident.
    """
    incident = models.ForeignKey(Incident, on_delete=models.CASCADE, related_name='updates')
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    update_type = models.CharField(max_length=50, choices=[
        ('comment', 'Comment'),
        ('status_change', 'Status Change'),
        ('assignment', 'Assignment'),
        ('escalation', 'Escalation'),
        ('evidence_added', 'Evidence Added'),
        ('playbook_executed', 'Playbook Executed'),
    ])
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_internal = models.BooleanField(default=False, help_text="Internal notes not visible to external stakeholders")

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"{self.incident.incident_id} - {self.update_type} - {self.created_at}"


class TimelineEvent(models.Model):
    """
    Model for reconstructing incident timeline.
    """
    incident = models.ForeignKey(Incident, on_delete=models.CASCADE, related_name='timeline_events')
    event_time = models.DateTimeField(db_index=True)
    event_type = models.CharField(max_length=100)
    description = models.TextField()
    source = models.CharField(max_length=200, blank=True, help_text="Source of the event (SIEM, log, manual entry, etc.)")
    source_data = models.JSONField(default=dict, blank=True)
    severity = models.CharField(max_length=20, choices=Incident.SEVERITY_CHOICES, default='low')
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['event_time']
        indexes = [
            models.Index(fields=['incident', 'event_time']),
        ]

    def __str__(self):
        return f"{self.incident.incident_id} - {self.event_time} - {self.event_type}"


class Stakeholder(models.Model):
    """
    Model for managing incident stakeholders.
    """
    incident = models.ForeignKey(Incident, on_delete=models.CASCADE, related_name='stakeholders')
    stakeholder_type = models.CharField(max_length=50, choices=[
        ('internal', 'Internal Team'),
        ('management', 'Management'),
        ('legal', 'Legal'),
        ('hr', 'HR'),
        ('pr', 'Public Relations'),
        ('customer', 'Customer'),
        ('partner', 'Partner'),
        ('regulatory', 'Regulatory Authority'),
        ('law_enforcement', 'Law Enforcement'),
    ])
    name = models.CharField(max_length=255)
    email = models.EmailField()
    phone = models.CharField(max_length=50, blank=True)
    organization = models.CharField(max_length=255, blank=True)
    notification_preference = models.CharField(max_length=20, choices=[
        ('email', 'Email'),
        ('sms', 'SMS'),
        ('phone', 'Phone'),
        ('all', 'All'),
    ], default='email')
    notify_on_status_change = models.BooleanField(default=True)
    notify_on_severity_change = models.BooleanField(default=True)
    notified_at = models.DateTimeField(null=True, blank=True)
    added_at = models.DateTimeField(auto_now_add=True)
    added_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)

    class Meta:
        unique_together = ['incident', 'email']

    def __str__(self):
        return f"{self.name} ({self.stakeholder_type}) - {self.incident.incident_id}"


class IncidentMetric(models.Model):
    """
    Model for storing incident metrics and KPIs.
    """
    incident = models.OneToOneField(Incident, on_delete=models.CASCADE, related_name='metrics')

    # Response Times
    time_to_acknowledge = models.DurationField(null=True, blank=True)
    time_to_triage = models.DurationField(null=True, blank=True)
    time_to_contain = models.DurationField(null=True, blank=True)
    time_to_resolve = models.DurationField(null=True, blank=True)

    # Counts
    evidence_count = models.IntegerField(default=0)
    timeline_event_count = models.IntegerField(default=0)
    stakeholder_notification_count = models.IntegerField(default=0)
    playbook_execution_count = models.IntegerField(default=0)

    # SLA Metrics
    sla_met = models.BooleanField(default=False)
    sla_breach_time = models.DurationField(null=True, blank=True)

    # Compliance
    notification_required = models.BooleanField(default=False)
    notification_completed = models.BooleanField(default=False)
    notification_time = models.DurationField(null=True, blank=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Metrics for {self.incident.incident_id}"
