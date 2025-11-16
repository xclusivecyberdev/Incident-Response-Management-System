"""
Notification models for stakeholder communication.
"""
from django.db import models
from django.contrib.auth.models import User
from incidents.models import Incident


class NotificationTemplate(models.Model):
    """
    Templates for incident notifications.
    """
    name = models.CharField(max_length=255, unique=True)
    description = models.TextField(blank=True)

    # Template type
    template_type = models.CharField(max_length=50, choices=[
        ('initial', 'Initial Notification'),
        ('update', 'Status Update'),
        ('escalation', 'Escalation'),
        ('resolution', 'Resolution'),
        ('regulatory', 'Regulatory Notification'),
        ('customer', 'Customer Notification'),
    ])

    # Content
    subject = models.CharField(max_length=255)
    body_template = models.TextField(help_text="Supports template variables: {{incident_id}}, {{severity}}, etc.")
    html_body_template = models.TextField(blank=True)

    # Channels
    email_enabled = models.BooleanField(default=True)
    sms_enabled = models.BooleanField(default=False)
    webhook_enabled = models.BooleanField(default=False)

    # Metadata
    severity_applicability = models.JSONField(default=list, blank=True)
    category_applicability = models.JSONField(default=list, blank=True)

    # Compliance
    regulatory_required = models.BooleanField(default=False)
    compliance_frameworks = models.JSONField(default=list, blank=True)

    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class Notification(models.Model):
    """
    Individual notifications sent for incidents.
    """
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('sending', 'Sending'),
        ('sent', 'Sent'),
        ('failed', 'Failed'),
        ('cancelled', 'Cancelled'),
    ]

    CHANNEL_CHOICES = [
        ('email', 'Email'),
        ('sms', 'SMS'),
        ('webhook', 'Webhook'),
        ('in_app', 'In-App'),
    ]

    # Basic information
    incident = models.ForeignKey(Incident, on_delete=models.CASCADE, related_name='notifications')
    template = models.ForeignKey(NotificationTemplate, on_delete=models.SET_NULL, null=True, blank=True)

    # Recipient
    recipient_type = models.CharField(max_length=50, choices=[
        ('user', 'System User'),
        ('stakeholder', 'Stakeholder'),
        ('external', 'External'),
        ('group', 'Group'),
    ])
    recipient_user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    recipient_email = models.EmailField(blank=True)
    recipient_phone = models.CharField(max_length=50, blank=True)
    recipient_name = models.CharField(max_length=255, blank=True)

    # Content
    subject = models.CharField(max_length=255)
    body = models.TextField()
    html_body = models.TextField(blank=True)

    # Delivery
    channel = models.CharField(max_length=20, choices=CHANNEL_CHOICES)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    priority = models.CharField(max_length=20, choices=[
        ('high', 'High'),
        ('normal', 'Normal'),
        ('low', 'Low'),
    ], default='normal')

    # Scheduling
    scheduled_at = models.DateTimeField(null=True, blank=True)
    sent_at = models.DateTimeField(null=True, blank=True)

    # Tracking
    delivery_attempts = models.IntegerField(default=0)
    last_attempt_at = models.DateTimeField(null=True, blank=True)
    error_message = models.TextField(blank=True)

    # Response tracking
    read_at = models.DateTimeField(null=True, blank=True)
    acknowledged_at = models.DateTimeField(null=True, blank=True)
    response_data = models.JSONField(default=dict, blank=True)

    # Metadata
    metadata = models.JSONField(default=dict, blank=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='created_notifications')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['incident', '-created_at']),
            models.Index(fields=['status', 'scheduled_at']),
        ]

    def __str__(self):
        return f"{self.incident.incident_id} - {self.subject} - {self.recipient_email or self.recipient_phone}"


class NotificationRule(models.Model):
    """
    Automated notification rules.
    """
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)

    # Trigger conditions
    trigger_on_creation = models.BooleanField(default=False)
    trigger_on_status_change = models.BooleanField(default=False)
    trigger_on_severity_change = models.BooleanField(default=False)
    trigger_on_assignment = models.BooleanField(default=False)
    trigger_on_escalation = models.BooleanField(default=False)
    trigger_on_sla_breach = models.BooleanField(default=False)

    # Conditions
    severity_filter = models.JSONField(default=list, blank=True, help_text="List of severities to trigger on")
    category_filter = models.JSONField(default=list, blank=True, help_text="List of categories to trigger on")
    status_filter = models.JSONField(default=list, blank=True, help_text="List of statuses to trigger on")

    # Notification settings
    template = models.ForeignKey(NotificationTemplate, on_delete=models.SET_NULL, null=True)
    notify_assigned_user = models.BooleanField(default=True)
    notify_incident_commander = models.BooleanField(default=True)
    notify_team_members = models.BooleanField(default=False)
    notify_stakeholders = models.BooleanField(default=False)
    additional_recipients = models.JSONField(default=list, blank=True, help_text="List of email addresses")

    # Channels
    use_email = models.BooleanField(default=True)
    use_sms = models.BooleanField(default=False)
    use_webhook = models.BooleanField(default=False)
    webhook_url = models.URLField(blank=True)

    # Scheduling
    delay_minutes = models.IntegerField(default=0, help_text="Delay notification by X minutes")

    # Status
    is_active = models.BooleanField(default=True)
    priority = models.IntegerField(default=0, help_text="Higher priority rules are evaluated first")

    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-priority', 'name']

    def __str__(self):
        return self.name


class NotificationLog(models.Model):
    """
    Audit log for notification system.
    """
    incident = models.ForeignKey(Incident, on_delete=models.CASCADE, related_name='notification_logs')
    notification = models.ForeignKey(Notification, on_delete=models.SET_NULL, null=True, blank=True)
    rule = models.ForeignKey(NotificationRule, on_delete=models.SET_NULL, null=True, blank=True)

    # Event details
    event_type = models.CharField(max_length=50, choices=[
        ('created', 'Created'),
        ('sent', 'Sent'),
        ('failed', 'Failed'),
        ('read', 'Read'),
        ('acknowledged', 'Acknowledged'),
        ('cancelled', 'Cancelled'),
    ])

    message = models.TextField()
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.incident.incident_id} - {self.event_type} - {self.created_at}"


class RegulatoryNotification(models.Model):
    """
    Track regulatory notifications (GDPR, breach notification laws, etc.).
    """
    incident = models.ForeignKey(Incident, on_delete=models.CASCADE, related_name='regulatory_notifications')

    # Regulatory details
    regulation_type = models.CharField(max_length=100, choices=[
        ('gdpr', 'GDPR - Data Breach Notification'),
        ('hipaa', 'HIPAA Breach Notification'),
        ('ccpa', 'CCPA Notification'),
        ('pci_dss', 'PCI DSS Incident Report'),
        ('sox', 'SOX Incident Report'),
        ('state_law', 'State Data Breach Law'),
        ('other', 'Other'),
    ])

    authority_name = models.CharField(max_length=255)
    authority_contact = models.TextField()

    # Notification requirements
    deadline = models.DateTimeField()
    notification_required_within = models.DurationField(help_text="Required notification timeframe")

    # Status
    status = models.CharField(max_length=20, choices=[
        ('pending', 'Pending'),
        ('draft', 'Draft Prepared'),
        ('review', 'Under Review'),
        ('approved', 'Approved'),
        ('submitted', 'Submitted'),
        ('acknowledged', 'Acknowledged'),
    ], default='pending')

    # Content
    notification_content = models.TextField(blank=True)
    attachments = models.JSONField(default=list, blank=True)

    # Tracking
    prepared_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='prepared_reg_notifications')
    reviewed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='reviewed_reg_notifications')
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='approved_reg_notifications')
    submitted_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='submitted_reg_notifications')

    # Timestamps
    prepared_at = models.DateTimeField(null=True, blank=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)
    approved_at = models.DateTimeField(null=True, blank=True)
    submitted_at = models.DateTimeField(null=True, blank=True)

    # Response
    authority_response = models.TextField(blank=True)
    acknowledgment_received_at = models.DateTimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['deadline']

    def __str__(self):
        return f"{self.incident.incident_id} - {self.regulation_type} - {self.authority_name}"
