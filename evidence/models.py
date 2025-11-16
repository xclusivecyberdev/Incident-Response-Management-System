"""
Evidence models for digital forensics and evidence preservation.
"""
from django.db import models
from django.contrib.auth.models import User
from django.core.validators import FileExtensionValidator
from incidents.models import Incident
import hashlib
import os


def evidence_file_path(instance, filename):
    """Generate file path for evidence uploads."""
    return f'evidence/{instance.incident.incident_id}/{filename}'


class Evidence(models.Model):
    """
    Model for managing digital evidence.
    """
    EVIDENCE_TYPE_CHOICES = [
        ('file', 'File/Document'),
        ('log', 'Log File'),
        ('screenshot', 'Screenshot'),
        ('network_capture', 'Network Capture (PCAP)'),
        ('memory_dump', 'Memory Dump'),
        ('disk_image', 'Disk Image'),
        ('email', 'Email'),
        ('database_export', 'Database Export'),
        ('api_response', 'API Response'),
        ('other', 'Other'),
    ]

    STATUS_CHOICES = [
        ('collected', 'Collected'),
        ('processing', 'Processing'),
        ('analyzed', 'Analyzed'),
        ('archived', 'Archived'),
        ('deleted', 'Deleted'),
    ]

    # Basic information
    incident = models.ForeignKey(Incident, on_delete=models.CASCADE, related_name='evidence')
    evidence_id = models.CharField(max_length=100, unique=True, db_index=True)
    name = models.CharField(max_length=255)
    description = models.TextField()
    evidence_type = models.CharField(max_length=50, choices=EVIDENCE_TYPE_CHOICES)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='collected')

    # File information
    file = models.FileField(upload_to=evidence_file_path, null=True, blank=True)
    file_size = models.BigIntegerField(null=True, blank=True, help_text="Size in bytes")
    file_hash_md5 = models.CharField(max_length=32, blank=True)
    file_hash_sha1 = models.CharField(max_length=40, blank=True)
    file_hash_sha256 = models.CharField(max_length=64, blank=True, db_index=True)
    mime_type = models.CharField(max_length=100, blank=True)

    # Chain of custody
    collected_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='collected_evidence')
    collected_at = models.DateTimeField(auto_now_add=True)
    collected_from = models.CharField(max_length=255, blank=True, help_text="Source system/location")

    # Metadata
    source_ip = models.GenericIPAddressField(null=True, blank=True)
    source_system = models.CharField(max_length=255, blank=True)
    acquisition_method = models.CharField(max_length=100, blank=True, help_text="How evidence was acquired")

    # Preservation
    is_encrypted = models.BooleanField(default=False)
    encryption_method = models.CharField(max_length=100, blank=True)
    is_compressed = models.BooleanField(default=False)
    original_location = models.TextField(blank=True)

    # Analysis
    analysis_status = models.CharField(max_length=50, choices=[
        ('pending', 'Pending Analysis'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('blocked', 'Blocked'),
    ], default='pending')
    analysis_notes = models.TextField(blank=True)
    findings = models.TextField(blank=True)
    tags = models.JSONField(default=list, blank=True)

    # Legal & Compliance
    legal_hold = models.BooleanField(default=False)
    retention_period = models.IntegerField(default=365, help_text="Retention period in days")
    can_be_deleted = models.BooleanField(default=False)
    deletion_scheduled_at = models.DateTimeField(null=True, blank=True)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-collected_at']
        verbose_name_plural = 'Evidence'
        indexes = [
            models.Index(fields=['incident', '-collected_at']),
            models.Index(fields=['file_hash_sha256']),
        ]

    def __str__(self):
        return f"{self.evidence_id} - {self.name}"

    def save(self, *args, **kwargs):
        # Generate evidence ID if not set
        if not self.evidence_id:
            from datetime import datetime
            timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
            self.evidence_id = f"EVD-{self.incident.incident_id}-{timestamp}"

        # Calculate file hashes if file is present
        if self.file and not self.file_hash_sha256:
            self.calculate_hashes()

        super().save(*args, **kwargs)

    def calculate_hashes(self):
        """Calculate cryptographic hashes of the evidence file."""
        if not self.file:
            return

        md5 = hashlib.md5()
        sha1 = hashlib.sha1()
        sha256 = hashlib.sha256()

        try:
            for chunk in self.file.chunks():
                md5.update(chunk)
                sha1.update(chunk)
                sha256.update(chunk)

            self.file_hash_md5 = md5.hexdigest()
            self.file_hash_sha1 = sha1.hexdigest()
            self.file_hash_sha256 = sha256.hexdigest()
            self.file_size = self.file.size
        except Exception as e:
            print(f"Error calculating hashes: {e}")


class ChainOfCustody(models.Model):
    """
    Track chain of custody for evidence.
    """
    evidence = models.ForeignKey(Evidence, on_delete=models.CASCADE, related_name='custody_records')

    # Transfer details
    transferred_from = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='transferred_evidence')
    transferred_to = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='received_evidence')
    transferred_at = models.DateTimeField(auto_now_add=True)

    # Purpose
    purpose = models.CharField(max_length=255)
    notes = models.TextField(blank=True)

    # Location
    location = models.CharField(max_length=255, blank=True)

    # Integrity verification
    hash_verified = models.BooleanField(default=False)
    hash_match = models.BooleanField(default=False)
    verification_notes = models.TextField(blank=True)

    class Meta:
        ordering = ['transferred_at']
        verbose_name_plural = 'Chain of Custody Records'

    def __str__(self):
        return f"{self.evidence.evidence_id} - {self.transferred_at}"


class EvidenceAnalysis(models.Model):
    """
    Detailed analysis of evidence.
    """
    evidence = models.ForeignKey(Evidence, on_delete=models.CASCADE, related_name='analyses')
    analyst = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)

    # Analysis details
    analysis_type = models.CharField(max_length=100, choices=[
        ('malware', 'Malware Analysis'),
        ('forensic', 'Forensic Analysis'),
        ('network', 'Network Analysis'),
        ('log', 'Log Analysis'),
        ('timeline', 'Timeline Analysis'),
        ('correlation', 'Correlation Analysis'),
        ('other', 'Other'),
    ])

    # Tools used
    tools_used = models.JSONField(default=list, blank=True, help_text="List of analysis tools")
    methodology = models.TextField(blank=True)

    # Findings
    findings = models.TextField()
    indicators_found = models.JSONField(default=list, blank=True, help_text="IOCs discovered")
    severity = models.CharField(max_length=20, choices=[
        ('critical', 'Critical'),
        ('high', 'High'),
        ('medium', 'Medium'),
        ('low', 'Low'),
        ('informational', 'Informational'),
    ])

    # Recommendations
    recommendations = models.TextField(blank=True)

    # Attachments
    report_file = models.FileField(upload_to='evidence/analysis_reports/', null=True, blank=True)
    supplementary_files = models.JSONField(default=list, blank=True)

    # Timestamps
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-started_at']
        verbose_name_plural = 'Evidence Analyses'

    def __str__(self):
        return f"{self.evidence.evidence_id} - {self.analysis_type} - {self.started_at}"


class ForensicImage(models.Model):
    """
    Track forensic disk/memory images.
    """
    incident = models.ForeignKey(Incident, on_delete=models.CASCADE, related_name='forensic_images')
    image_id = models.CharField(max_length=100, unique=True)

    # Image details
    image_type = models.CharField(max_length=50, choices=[
        ('disk', 'Disk Image'),
        ('memory', 'Memory Dump'),
        ('mobile', 'Mobile Device Image'),
        ('vm', 'Virtual Machine Image'),
    ])

    source_system = models.CharField(max_length=255)
    source_system_type = models.CharField(max_length=100, blank=True)
    operating_system = models.CharField(max_length=100, blank=True)

    # Acquisition
    acquisition_tool = models.CharField(max_length=100)
    acquisition_method = models.CharField(max_length=100)
    acquired_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    acquired_at = models.DateTimeField()

    # File information
    file_path = models.CharField(max_length=500)
    file_size = models.BigIntegerField(help_text="Size in bytes")
    file_format = models.CharField(max_length=50, help_text="E01, DD, AFF4, etc.")

    # Integrity
    hash_md5 = models.CharField(max_length=32)
    hash_sha256 = models.CharField(max_length=64, db_index=True)
    verified = models.BooleanField(default=False)
    verification_date = models.DateTimeField(null=True, blank=True)

    # Metadata
    metadata = models.JSONField(default=dict, blank=True)
    notes = models.TextField(blank=True)

    # Storage
    storage_location = models.CharField(max_length=500)
    is_archived = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-acquired_at']

    def __str__(self):
        return f"{self.image_id} - {self.source_system}"
