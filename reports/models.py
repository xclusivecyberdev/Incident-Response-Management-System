"""
Reporting models for post-incident reports and analytics.
"""
from django.db import models
from django.contrib.auth.models import User
from incidents.models import Incident


class PostIncidentReport(models.Model):
    """
    Post-incident review report.
    """
    incident = models.OneToOneField(Incident, on_delete=models.CASCADE, related_name='post_incident_report')

    # Report metadata
    title = models.CharField(max_length=255)
    report_date = models.DateField()
    report_version = models.CharField(max_length=20, default='1.0')

    # Executive Summary
    executive_summary = models.TextField(help_text="High-level overview for executives")

    # Incident Overview
    incident_overview = models.TextField()
    timeline_summary = models.TextField(blank=True)
    scope_of_impact = models.TextField()

    # Analysis
    root_cause_analysis = models.TextField()
    contributing_factors = models.TextField(blank=True)
    attack_chain = models.TextField(blank=True, help_text="Kill chain/attack path")

    # Response Actions
    detection_methods = models.TextField()
    containment_actions = models.TextField()
    eradication_actions = models.TextField()
    recovery_actions = models.TextField()

    # Impact Assessment
    business_impact = models.TextField()
    financial_impact = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    data_impact = models.TextField(blank=True)
    reputational_impact = models.TextField(blank=True)

    # Lessons Learned
    what_went_well = models.TextField()
    what_could_improve = models.TextField()
    lessons_learned = models.TextField()

    # Recommendations
    immediate_actions = models.TextField(help_text="Actions to take immediately")
    short_term_recommendations = models.TextField(help_text="Actions within 30-90 days")
    long_term_recommendations = models.TextField(help_text="Strategic improvements")

    # Metrics
    time_to_detect = models.DurationField(null=True, blank=True)
    time_to_contain = models.DurationField(null=True, blank=True)
    time_to_resolve = models.DurationField(null=True, blank=True)
    total_response_time = models.DurationField(null=True, blank=True)

    # Team Performance
    team_performance_notes = models.TextField(blank=True)
    playbook_effectiveness = models.TextField(blank=True)
    tool_effectiveness = models.TextField(blank=True)

    # Compliance
    compliance_issues = models.TextField(blank=True)
    regulatory_notifications = models.TextField(blank=True)

    # Appendices
    appendices = models.JSONField(default=dict, blank=True, help_text="Additional documentation, charts, etc.")

    # File attachment
    report_file = models.FileField(upload_to='reports/post_incident/', null=True, blank=True)

    # Status
    status = models.CharField(max_length=20, choices=[
        ('draft', 'Draft'),
        ('review', 'Under Review'),
        ('approved', 'Approved'),
        ('published', 'Published'),
    ], default='draft')

    # Participants
    author = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='authored_reports')
    reviewers = models.ManyToManyField(User, blank=True, related_name='reviewed_reports')
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='approved_reports')
    approved_at = models.DateTimeField(null=True, blank=True)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    published_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-report_date']

    def __str__(self):
        return f"PIR - {self.incident.incident_id} - {self.title}"


class ReportTemplate(models.Model):
    """
    Templates for generating reports.
    """
    name = models.CharField(max_length=255, unique=True)
    description = models.TextField(blank=True)

    template_type = models.CharField(max_length=50, choices=[
        ('post_incident', 'Post-Incident Report'),
        ('executive', 'Executive Summary'),
        ('technical', 'Technical Report'),
        ('compliance', 'Compliance Report'),
        ('metrics', 'Metrics Dashboard'),
    ])

    # Template content (JSON structure defining sections)
    template_structure = models.JSONField(default=dict)
    html_template = models.TextField(blank=True)

    # Metadata
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)
    is_default = models.BooleanField(default=False)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class Dashboard(models.Model):
    """
    Customizable dashboards for different roles.
    """
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)

    # Role-based access
    dashboard_type = models.CharField(max_length=50, choices=[
        ('analyst', 'Security Analyst'),
        ('manager', 'Incident Manager'),
        ('executive', 'Executive'),
        ('compliance', 'Compliance Officer'),
        ('custom', 'Custom'),
    ])

    # Layout configuration
    layout = models.JSONField(default=dict, help_text="Dashboard widget layout configuration")
    widgets = models.JSONField(default=list, help_text="List of widgets to display")

    # Filters
    default_time_range = models.CharField(max_length=50, default='last_30_days')
    default_filters = models.JSONField(default=dict, blank=True)

    # Access control
    is_public = models.BooleanField(default=False)
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='owned_dashboards')
    shared_with = models.ManyToManyField(User, blank=True, related_name='shared_dashboards')

    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['dashboard_type', 'name']

    def __str__(self):
        return f"{self.name} ({self.dashboard_type})"


class MetricSnapshot(models.Model):
    """
    Store periodic snapshots of key metrics.
    """
    snapshot_date = models.DateField(db_index=True)
    snapshot_type = models.CharField(max_length=50, choices=[
        ('daily', 'Daily'),
        ('weekly', 'Weekly'),
        ('monthly', 'Monthly'),
        ('quarterly', 'Quarterly'),
    ])

    # Incident metrics
    total_incidents = models.IntegerField(default=0)
    open_incidents = models.IntegerField(default=0)
    closed_incidents = models.IntegerField(default=0)
    critical_incidents = models.IntegerField(default=0)
    high_incidents = models.IntegerField(default=0)
    medium_incidents = models.IntegerField(default=0)
    low_incidents = models.IntegerField(default=0)

    # Response time metrics
    avg_time_to_detect = models.DurationField(null=True, blank=True)
    avg_time_to_contain = models.DurationField(null=True, blank=True)
    avg_time_to_resolve = models.DurationField(null=True, blank=True)

    # SLA metrics
    sla_compliance_rate = models.FloatField(null=True, blank=True)
    sla_breaches = models.IntegerField(default=0)

    # Category breakdown
    incident_by_category = models.JSONField(default=dict)

    # Team metrics
    active_analysts = models.IntegerField(default=0)
    avg_incidents_per_analyst = models.FloatField(null=True, blank=True)

    # Playbook metrics
    playbooks_executed = models.IntegerField(default=0)
    playbook_success_rate = models.FloatField(null=True, blank=True)

    # Evidence metrics
    evidence_collected = models.IntegerField(default=0)
    avg_evidence_per_incident = models.FloatField(null=True, blank=True)

    # Notification metrics
    notifications_sent = models.IntegerField(default=0)
    stakeholders_notified = models.IntegerField(default=0)

    # Additional metrics
    custom_metrics = models.JSONField(default=dict, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-snapshot_date']
        unique_together = ['snapshot_date', 'snapshot_type']

    def __str__(self):
        return f"{self.snapshot_type} - {self.snapshot_date}"


class ScheduledReport(models.Model):
    """
    Automated scheduled reports.
    """
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)

    # Report configuration
    template = models.ForeignKey(ReportTemplate, on_delete=models.SET_NULL, null=True)
    report_type = models.CharField(max_length=50, choices=[
        ('incident_summary', 'Incident Summary'),
        ('metrics', 'Metrics Report'),
        ('compliance', 'Compliance Report'),
        ('executive', 'Executive Dashboard'),
    ])

    # Schedule
    frequency = models.CharField(max_length=20, choices=[
        ('daily', 'Daily'),
        ('weekly', 'Weekly'),
        ('monthly', 'Monthly'),
        ('quarterly', 'Quarterly'),
    ])
    day_of_week = models.IntegerField(null=True, blank=True, help_text="0=Monday, 6=Sunday")
    day_of_month = models.IntegerField(null=True, blank=True)
    time_of_day = models.TimeField(default='09:00')

    # Recipients
    recipients = models.JSONField(default=list, help_text="List of email addresses")
    include_attachments = models.BooleanField(default=True)

    # Filters
    severity_filter = models.JSONField(default=list, blank=True)
    category_filter = models.JSONField(default=list, blank=True)
    time_range = models.CharField(max_length=50, default='last_period')

    # Status
    is_active = models.BooleanField(default=True)
    last_run_at = models.DateTimeField(null=True, blank=True)
    next_run_at = models.DateTimeField(null=True, blank=True)

    # Metadata
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.frequency})"


class ReportExecution(models.Model):
    """
    Track report generation executions.
    """
    scheduled_report = models.ForeignKey(ScheduledReport, on_delete=models.CASCADE, null=True, blank=True, related_name='executions')
    report_type = models.CharField(max_length=50)

    # Execution details
    executed_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=[
        ('pending', 'Pending'),
        ('running', 'Running'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ], default='pending')

    # Results
    report_file = models.FileField(upload_to='reports/generated/', null=True, blank=True)
    execution_time_seconds = models.IntegerField(null=True, blank=True)
    record_count = models.IntegerField(null=True, blank=True)

    # Error tracking
    error_message = models.TextField(blank=True)

    # Metadata
    parameters = models.JSONField(default=dict, blank=True)
    generated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)

    class Meta:
        ordering = ['-executed_at']

    def __str__(self):
        return f"{self.report_type} - {self.executed_at}"
