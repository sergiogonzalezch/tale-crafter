from django.db import models

from apps.common.models.constraints import choices_check
from apps.common.models.mixins import TimestampedModel, UUIDModel
from apps.common.models.soft_delete import SoftDeleteModel


class EntityType(models.TextChoices):
    CHARACTER = "character"
    CREATURE = "creature"
    LOCATION = "location"
    FACTION = "faction"
    ITEM = "item"
    EVENT = "event"


class Entity(UUIDModel, TimestampedModel, SoftDeleteModel):
    Type = EntityType
    soft_delete_children = ("contents",)

    project = models.ForeignKey(
        "projects.Project", on_delete=models.CASCADE, related_name="entities"
    )
    entity_type = models.CharField(max_length=30, choices=EntityType.choices)
    name = models.CharField(max_length=200)
    role_or_title = models.CharField(max_length=150, blank=True, default="")
    tags = models.JSONField(default=list, blank=True)
    summary = models.TextField(blank=True, default="")

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["project", "name"],
                condition=models.Q(is_deleted=False),
                name="uq_entity_project_name",
            ),
            choices_check("entity_type", EntityType, name="ck_entity_type"),
        ]
