from rest_framework import serializers

from apps.documents.models import Document


class DocumentSerializer(serializers.ModelSerializer):
    project_id = serializers.UUIDField()

    class Meta:
        model = Document
        fields = ["id", "project_id", "filename", "file_type", "status", "created_at"]
