from django.contrib import admin
from .models import Evidence, ChainOfCustody, EvidenceAnalysis, ForensicImage

@admin.register(Evidence)
class EvidenceAdmin(admin.ModelAdmin):
    list_display = ['evidence_id', 'name', 'incident', 'evidence_type', 'status', 'collected_by', 'collected_at']
    list_filter = ['evidence_type', 'status', 'legal_hold', 'analysis_status']
    search_fields = ['evidence_id', 'name', 'file_hash_sha256']
    readonly_fields = ['evidence_id', 'file_hash_md5', 'file_hash_sha1', 'file_hash_sha256', 'created_at', 'updated_at']

@admin.register(ChainOfCustody)
class ChainOfCustodyAdmin(admin.ModelAdmin):
    list_display = ['evidence', 'transferred_from', 'transferred_to', 'purpose', 'transferred_at', 'hash_verified']
    list_filter = ['hash_verified', 'hash_match', 'transferred_at']
    readonly_fields = ['transferred_at']

@admin.register(EvidenceAnalysis)
class EvidenceAnalysisAdmin(admin.ModelAdmin):
    list_display = ['evidence', 'analysis_type', 'analyst', 'severity', 'started_at', 'completed_at']
    list_filter = ['analysis_type', 'severity']
    readonly_fields = ['started_at']

@admin.register(ForensicImage)
class ForensicImageAdmin(admin.ModelAdmin):
    list_display = ['image_id', 'incident', 'image_type', 'source_system', 'acquired_by', 'acquired_at', 'verified']
    list_filter = ['image_type', 'verified', 'is_archived']
    search_fields = ['image_id', 'source_system', 'hash_sha256']
