"""
Playbook models for automated incident response.
"""
from django.db import models
from django.contrib.auth.models import User
from incidents.models import Incident


class Playbook(models.Model):
    """
    Model for incident response playbooks.
    """
    name = models.CharField(max_length=255, unique=True)
    description = models.TextField()
    category = models.CharField(max_length=50, choices=[
        ('malware', 'Malware Response'),
        ('phishing', 'Phishing Response'),
        ('data_breach', 'Data Breach Response'),
        ('ddos', 'DDoS Mitigation'),
        ('ransomware', 'Ransomware Response'),
        ('unauthorized_access', 'Unauthorized Access'),
        ('general', 'General Response'),
    ])
    severity_applicability = models.JSONField(default=list, help_text="List of severities this playbook applies to")

    # Playbook metadata
    version = models.CharField(max_length=20, default='1.0')
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='created_playbooks')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_reviewed = models.DateTimeField(null=True, blank=True)

    # Status
    is_active = models.BooleanField(default=True)
    is_automated = models.BooleanField(default=False, help_text="Can this playbook be fully automated?")
    requires_approval = models.BooleanField(default=False, help_text="Requires approval before execution")

    # Compliance
    compliance_frameworks = models.JSONField(default=list, blank=True, help_text="NIST, GDPR, ISO27001, etc.")

    # Execution settings
    execution_timeout = models.IntegerField(default=3600, help_text="Maximum execution time in seconds")
    parallel_execution = models.BooleanField(default=False)

    # Documentation
    prerequisites = models.TextField(blank=True)
    expected_outcome = models.TextField(blank=True)
    rollback_procedure = models.TextField(blank=True)

    # Statistics
    execution_count = models.IntegerField(default=0)
    success_count = models.IntegerField(default=0)
    failure_count = models.IntegerField(default=0)
    average_duration = models.DurationField(null=True, blank=True)

    class Meta:
        ordering = ['name']
        permissions = [
            ("can_execute_playbook", "Can execute playbooks"),
            ("can_approve_playbook", "Can approve playbook execution"),
        ]

    def __str__(self):
        return f"{self.name} (v{self.version})"

    @property
    def success_rate(self):
        """Calculate playbook success rate."""
        if self.execution_count == 0:
            return 0
        return (self.success_count / self.execution_count) * 100


class PlaybookStep(models.Model):
    """
    Individual steps within a playbook.
    """
    playbook = models.ForeignKey(Playbook, on_delete=models.CASCADE, related_name='steps')
    step_number = models.IntegerField()
    name = models.CharField(max_length=255)
    description = models.TextField()

    # Step type
    step_type = models.CharField(max_length=50, choices=[
        ('manual', 'Manual Action'),
        ('automated', 'Automated Task'),
        ('decision', 'Decision Point'),
        ('notification', 'Send Notification'),
        ('api_call', 'API Call'),
        ('script', 'Run Script'),
        ('investigation', 'Investigation Task'),
        ('containment', 'Containment Action'),
        ('documentation', 'Documentation'),
    ])

    # Automation details
    is_automated = models.BooleanField(default=False)
    automation_script = models.TextField(blank=True, help_text="Python code or shell script")
    api_endpoint = models.CharField(max_length=500, blank=True)
    api_method = models.CharField(max_length=10, choices=[
        ('GET', 'GET'),
        ('POST', 'POST'),
        ('PUT', 'PUT'),
        ('DELETE', 'DELETE'),
    ], blank=True)
    api_payload = models.JSONField(default=dict, blank=True)

    # Execution details
    estimated_duration = models.DurationField(null=True, blank=True)
    timeout = models.IntegerField(null=True, blank=True, help_text="Step timeout in seconds")
    required = models.BooleanField(default=True)
    can_skip = models.BooleanField(default=False)

    # Decision logic
    decision_criteria = models.TextField(blank=True)
    success_condition = models.TextField(blank=True, help_text="Condition to mark step as successful")

    # Dependencies
    depends_on_steps = models.ManyToManyField('self', symmetrical=False, blank=True, related_name='dependent_steps')

    # Rollback
    has_rollback = models.BooleanField(default=False)
    rollback_script = models.TextField(blank=True)

    class Meta:
        ordering = ['playbook', 'step_number']
        unique_together = ['playbook', 'step_number']

    def __str__(self):
        return f"{self.playbook.name} - Step {self.step_number}: {self.name}"


class PlaybookExecution(models.Model):
    """
    Track playbook executions for incidents.
    """
    STATUS_CHOICES = [
        ('pending', 'Pending Approval'),
        ('running', 'Running'),
        ('paused', 'Paused'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('cancelled', 'Cancelled'),
    ]

    incident = models.ForeignKey(Incident, on_delete=models.CASCADE, related_name='playbook_executions')
    playbook = models.ForeignKey(Playbook, on_delete=models.SET_NULL, null=True)

    # Execution details
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    started_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='started_executions')
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    # Approval
    requires_approval = models.BooleanField(default=False)
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='approved_executions')
    approved_at = models.DateTimeField(null=True, blank=True)
    approval_notes = models.TextField(blank=True)

    # Results
    total_steps = models.IntegerField(default=0)
    completed_steps = models.IntegerField(default=0)
    failed_steps = models.IntegerField(default=0)
    skipped_steps = models.IntegerField(default=0)

    # Error tracking
    error_message = models.TextField(blank=True)
    error_step = models.ForeignKey(PlaybookStep, on_delete=models.SET_NULL, null=True, blank=True)

    # Output
    execution_log = models.TextField(blank=True)
    execution_results = models.JSONField(default=dict, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.playbook.name if self.playbook else 'Unknown'} - {self.incident.incident_id}"

    @property
    def duration(self):
        """Calculate execution duration."""
        if self.started_at and self.completed_at:
            return self.completed_at - self.started_at
        return None

    @property
    def progress_percentage(self):
        """Calculate execution progress."""
        if self.total_steps == 0:
            return 0
        return (self.completed_steps / self.total_steps) * 100


class StepExecution(models.Model):
    """
    Track individual step executions.
    """
    playbook_execution = models.ForeignKey(PlaybookExecution, on_delete=models.CASCADE, related_name='step_executions')
    step = models.ForeignKey(PlaybookStep, on_delete=models.SET_NULL, null=True)

    # Execution details
    status = models.CharField(max_length=20, choices=[
        ('pending', 'Pending'),
        ('running', 'Running'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('skipped', 'Skipped'),
    ], default='pending')

    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    executed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)

    # Results
    output = models.TextField(blank=True)
    error_message = models.TextField(blank=True)
    result_data = models.JSONField(default=dict, blank=True)

    # Metadata
    notes = models.TextField(blank=True)
    attachments = models.JSONField(default=list, blank=True)

    class Meta:
        ordering = ['playbook_execution', 'step__step_number']

    def __str__(self):
        return f"{self.step.name if self.step else 'Unknown Step'} - {self.status}"

    @property
    def duration(self):
        """Calculate step execution duration."""
        if self.started_at and self.completed_at:
            return self.completed_at - self.started_at
        return None


class PlaybookTemplate(models.Model):
    """
    Pre-configured playbook templates for common scenarios.
    """
    name = models.CharField(max_length=255)
    description = models.TextField()
    scenario = models.CharField(max_length=100)
    template_data = models.JSONField(help_text="JSON structure for creating playbook")
    compliance_frameworks = models.JSONField(default=list, blank=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_public = models.BooleanField(default=True)
    usage_count = models.IntegerField(default=0)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name
