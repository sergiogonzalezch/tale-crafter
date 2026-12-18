from rest_framework import serializers

from apps.entities.models import Entity, EntityContent


class EntitySerializer(serializers.ModelSerializer):
    project_id = serializers.UUIDField()
    tags = serializers.ListField(child=serializers.CharField())

    class Meta:
        model = Entity
        fields = [
            "id",
            "project_id",
            "entity_type",
            "name",
            "role_or_title",
            "tags",
            "summary",
            "created_at",
        ]


class EntityUpdateSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=200, required=False)
    role_or_title = serializers.CharField(max_length=150, required=False, allow_blank=True)
    tags = serializers.ListField(child=serializers.CharField(max_length=50), required=False)
    summary = serializers.CharField(required=False, allow_blank=True)


class EntityCreateSerializer(EntityUpdateSerializer):
    project_id = serializers.UUIDField()
    entity_type = serializers.ChoiceField(choices=Entity.Type.choices)
    name = serializers.CharField(max_length=200)


class ContentSerializer(serializers.ModelSerializer):
    entity_id = serializers.UUIDField()

    class Meta:
        model = EntityContent
        fields = [
            "id",
            "entity_id",
            "category",
            "body",
            "state",
            "created_at",
            "edited_at",
            "confirmed_at",
        ]


class ContentCreateSerializer(serializers.Serializer):
    generated_text_id = serializers.UUIDField()


class ContentUpdateSerializer(serializers.Serializer):
    body = serializers.CharField(trim_whitespace=False)
