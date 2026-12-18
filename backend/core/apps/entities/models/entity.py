from django.db import models

from apps.common.models.mixins import TimestampedModel, UUIDModel


class Entity(UUIDModel, TimestampedModel):
    class Type(models.TextChoices):
        CHARACTER = "character"
        CREATURE = "creature"
        LOCATION = "location"
        FACTION = "faction"
        ITEM = "item"
        EVENT = "event"

    project = models.ForeignKey(
        "projects.Project", on_delete=models.CASCADE, related_name="entities"
    )
    entity_type = models.CharField(max_length=30, choices=Type.choices)
    name = models.CharField(max_length=200)
    role_or_title = models.CharField(max_length=150, blank=True, default="")
    tags = models.JSONField(default=list, blank=True)
    summary = models.TextField(blank=True, default="")

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["project", "name"], name="uq_entity_project_name")
        ]
