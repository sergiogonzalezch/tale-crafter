from rest_framework import serializers

from apps.projects.models import Project


class ProjectSerializer(serializers.ModelSerializer):
    class Meta:
        model = Project
        fields = ["id", "name", "created_at"]


class ProjectWriteSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=200)
