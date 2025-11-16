"""
Compliance models for GDPR, NIST, and other regulatory frameworks.
"""
from django.db import models
from django.contrib.auth.models import User
from incidents.models import Incident


class ComplianceFramework(models.Model):
    """
    Compliance frameworks (GDPR, NIST, ISO27001, etc.).
    """
    name = models.CharField(max_length=100, unique=True)
    full_name = models.CharField(max_length=255)
    description = models.TextField()
    version = models.CharField(max_length=50, blank=True)
    category = models.CharField(max_length=50, choices=[
        ('privacy', 'Privacy'),
        ('security', 'Security'),
        ('industry', 'Industry-Specific'),
        ('regional', 'Regional'),
    ])

    # Requirements
    requires_breach_notification = models.BooleanField(default=False)
    notification_deadline_hours = models.IntegerField(null=True, blank=True)
    documentation_requirements = models.TextField(blank=True)

    # Metadata
    regulatory_authority = models.CharField(max_length=255, blank=True)
    jurisdiction = models.CharField(max_length=100, blank=True)
    effective_date = models.DateField(null=True, blank=True)

    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f"{self.name} - {self.full_name}"


class ComplianceRequirement(models.Model):
    """
    Specific requirements within a compliance framework.
    """
    framework = models.ForeignKey(ComplianceFramework, on_delete=models.CASCADE, related_name='requirements')
    requirement_id = models.CharField(max_length=50)
    title = models.CharField(max_length=255)
    description = models.TextField()
    category = models.CharField(max_length=100, blank=True)

    # Implementation
    implementation_guidance = models.TextField(blank=True)
    verification_method = models.TextField(blank=True)

    # Incident response specific
    applies_to_incident_response = models.BooleanField(default=False)
    required_for_incidents = models.BooleanField(default=False)

    # Metadata
    parent_requirement = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True, related_name='sub_requirements')
    priority = models.CharField(max_length=20, choices=[
        ('mandatory', 'Mandatory'),
        ('recommended', 'Recommended'),
        ('optional', 'Optional'),
    ], default='mandatory')

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['framework', 'requirement_id']
        unique_together = ['framework', 'requirement_id']

    def __str__(self):
        return f"{self.framework.name} - {self.requirement_id}: {self.title}"


class IncidentCompliance(models.Model):
    """
    Track compliance requirements for specific incidents.
    """
    incident = models.ForeignKey(Incident, on_delete=models.CASCADE, related_name='compliance_tracking')
    framework = models.ForeignKey(ComplianceFramework, on_delete=models.CASCADE)

    # Applicability
    is_applicable = models.BooleanField(default=True)
    applicability_notes = models.TextField(blank=True)
    determined_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='compliance_determinations')
    determined_at = models.DateTimeField(auto_now_add=True)

    # Notification requirements
    notification_required = models.BooleanField(default=False)
    notification_deadline = models.DateTimeField(null=True, blank=True)
    notification_completed = models.BooleanField(default=False)
    notification_completed_at = models.DateTimeField(null=True, blank=True)

    # Overall compliance status
    status = models.CharField(max_length=20, choices=[
        ('pending', 'Pending Review'),
        ('compliant', 'Compliant'),
        ('partial', 'Partially Compliant'),
        ('non_compliant', 'Non-Compliant'),
        ('not_applicable', 'Not Applicable'),
    ], default='pending')

    # Tracking
    assigned_to = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_compliance')
    reviewed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='reviewed_compliance')
    reviewed_at = models.DateTimeField(null=True, blank=True)

    # Documentation
    compliance_notes = models.TextField(blank=True)
    evidence_references = models.JSONField(default=list, blank=True)
    gaps = models.TextField(blank=True)
    remediation_plan = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['incident', 'framework']
        unique_together = ['incident', 'framework']
        verbose_name_plural = 'Incident Compliance Records'

    def __str__(self):
        return f"{self.incident.incident_id} - {self.framework.name}"


class ComplianceChecklist(models.Model):
    """
    Checklist items for compliance verification.
    """
    incident_compliance = models.ForeignKey(IncidentCompliance, on_delete=models.CASCADE, related_name='checklist_items')
    requirement = models.ForeignKey(ComplianceRequirement, on_delete=models.CASCADE)

    # Status
    status = models.CharField(max_length=20, choices=[
        ('not_started', 'Not Started'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('not_applicable', 'Not Applicable'),
        ('failed', 'Failed'),
    ], default='not_started')

    # Implementation
    implementation_notes = models.TextField(blank=True)
    evidence = models.TextField(blank=True)
    evidence_files = models.JSONField(default=list, blank=True)

    # Tracking
    assigned_to = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    completed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='completed_checklist_items')
    completed_at = models.DateTimeField(null=True, blank=True)

    # Verification
    verified = models.BooleanField(default=False)
    verified_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='verified_checklist_items')
    verified_at = models.DateTimeField(null=True, blank=True)
    verification_notes = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['requirement__requirement_id']
        unique_together = ['incident_compliance', 'requirement']

    def __str__(self):
        return f"{self.incident_compliance.incident.incident_id} - {self.requirement.requirement_id}"


class GDPRAssessment(models.Model):
    """
    GDPR-specific assessment for incidents involving personal data.
    """
    incident = models.OneToOneField(Incident, on_delete=models.CASCADE, related_name='gdpr_assessment')

    # Data breach determination
    is_personal_data_breach = models.BooleanField(default=False)
    breach_type = models.CharField(max_length=50, choices=[
        ('confidentiality', 'Confidentiality Breach'),
        ('availability', 'Availability Breach'),
        ('integrity', 'Integrity Breach'),
        ('multiple', 'Multiple Types'),
    ], blank=True)

    # Impact assessment
    number_of_data_subjects = models.IntegerField(null=True, blank=True)
    data_categories = models.JSONField(default=list, blank=True, help_text="Types of personal data affected")
    special_category_data = models.BooleanField(default=False, help_text="Sensitive personal data under GDPR")
    special_category_types = models.JSONField(default=list, blank=True)

    # Risk assessment
    risk_level = models.CharField(max_length=20, choices=[
        ('low', 'Low Risk'),
        ('high', 'High Risk'),
    ], default='low')
    risk_assessment_notes = models.TextField(blank=True)
    likely_consequences = models.TextField(blank=True)

    # Notification requirements
    dpa_notification_required = models.BooleanField(default=False, help_text="Data Protection Authority notification")
    dpa_notification_deadline = models.DateTimeField(null=True, blank=True)
    dpa_notification_completed = models.BooleanField(default=False)
    dpa_notification_date = models.DateTimeField(null=True, blank=True)
    dpa_notification_reference = models.CharField(max_length=100, blank=True)

    data_subject_notification_required = models.BooleanField(default=False)
    data_subject_notification_completed = models.BooleanField(default=False)
    data_subjects_notified_count = models.IntegerField(default=0)

    # Documentation
    breach_register_entry = models.TextField(blank=True)
    mitigation_measures = models.TextField(blank=True)
    breach_log_reference = models.CharField(max_length=100, blank=True)

    # Assessment metadata
    assessed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='gdpr_assessments')
    assessed_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'GDPR Assessment'
        verbose_name_plural = 'GDPR Assessments'

    def __str__(self):
        return f"GDPR Assessment - {self.incident.incident_id}"


class NISTAssessment(models.Model):
    """
    NIST Cybersecurity Framework assessment.
    """
    incident = models.OneToOneField(Incident, on_delete=models.CASCADE, related_name='nist_assessment')

    # NIST CSF Functions
    identify_score = models.IntegerField(null=True, blank=True, help_text="1-5 score")
    protect_score = models.IntegerField(null=True, blank=True, help_text="1-5 score")
    detect_score = models.IntegerField(null=True, blank=True, help_text="1-5 score")
    respond_score = models.IntegerField(null=True, blank=True, help_text="1-5 score")
    recover_score = models.IntegerField(null=True, blank=True, help_text="1-5 score")

    # NIST 800-61 Incident Response phases
    preparation_effectiveness = models.CharField(max_length=20, choices=[
        ('poor', 'Poor'),
        ('fair', 'Fair'),
        ('good', 'Good'),
        ('excellent', 'Excellent'),
    ], blank=True)

    detection_analysis_notes = models.TextField(blank=True)
    containment_eradication_recovery_notes = models.TextField(blank=True)
    post_incident_activity_notes = models.TextField(blank=True)

    # Categorization (NIST SP 800-61)
    functional_impact = models.CharField(max_length=20, choices=[
        ('none', 'None'),
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
    ], blank=True)

    information_impact = models.CharField(max_length=20, choices=[
        ('none', 'None'),
        ('privacy_breach', 'Privacy Breach'),
        ('proprietary_breach', 'Proprietary Breach'),
        ('integrity_loss', 'Integrity Loss'),
    ], blank=True)

    recoverability = models.CharField(max_length=20, choices=[
        ('regular', 'Regular'),
        ('supplemented', 'Supplemented'),
        ('extended', 'Extended'),
        ('not_recoverable', 'Not Recoverable'),
    ], blank=True)

    # Recommendations
    control_improvements = models.TextField(blank=True)
    procedure_improvements = models.TextField(blank=True)

    # Assessment metadata
    assessed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    assessed_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'NIST Assessment'
        verbose_name_plural = 'NIST Assessments'

    def __str__(self):
        return f"NIST Assessment - {self.incident.incident_id}"


class ComplianceReport(models.Model):
    """
    Generate compliance reports.
    """
    title = models.CharField(max_length=255)
    framework = models.ForeignKey(ComplianceFramework, on_delete=models.CASCADE)
    report_type = models.CharField(max_length=50, choices=[
        ('incident', 'Single Incident'),
        ('period', 'Period Report'),
        ('annual', 'Annual Report'),
        ('audit', 'Audit Report'),
    ])

    # Scope
    incident = models.ForeignKey(Incident, on_delete=models.CASCADE, null=True, blank=True)
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)

    # Content
    executive_summary = models.TextField(blank=True)
    findings = models.TextField(blank=True)
    recommendations = models.TextField(blank=True)
    report_data = models.JSONField(default=dict, blank=True)

    # File
    report_file = models.FileField(upload_to='compliance/reports/', null=True, blank=True)

    # Metadata
    generated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    generated_at = models.DateTimeField(auto_now_add=True)
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='approved_compliance_reports')
    approved_at = models.DateTimeField(null=True, blank=True)

    status = models.CharField(max_length=20, choices=[
        ('draft', 'Draft'),
        ('review', 'Under Review'),
        ('approved', 'Approved'),
        ('published', 'Published'),
    ], default='draft')

    class Meta:
        ordering = ['-generated_at']

    def __str__(self):
        return f"{self.title} - {self.framework.name}"
