from rest_framework import serializers
from .models import Evidence, ChainOfCustody, EvidenceAnalysis, ForensicImage

class EvidenceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Evidence
        fields = '__all__'
        read_only_fields = ['evidence_id', 'file_hash_md5', 'file_hash_sha1', 'file_hash_sha256', 'created_at', 'updated_at']

class ChainOfCustodySerializer(serializers.ModelSerializer):
    class Meta:
        model = ChainOfCustody
        fields = '__all__'
        read_only_fields = ['transferred_at']

class EvidenceAnalysisSerializer(serializers.ModelSerializer):
    class Meta:
        model = EvidenceAnalysis
        fields = '__all__'
        read_only_fields = ['started_at']

class ForensicImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ForensicImage
        fields = '__all__'
        read_only_fields = ['created_at']
