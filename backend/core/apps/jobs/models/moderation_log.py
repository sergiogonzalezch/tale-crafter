from django.db import models

from apps.common.models.constraints import choices_check
from apps.common.models.mixins import TimestampedModel, UUIDModel


class ModerationLayer(models.TextChoices):
    INPUT = "input"
    OUTPUT = "output"
    DOCUMENT = "document"


class ModerationLog(UUIDModel, TimestampedModel):
    # Soft reference, not a foreign key: no deletion may remove evidence (BR-007).
    job_id = models.UUIDField(null=True, blank=True)
    layer = models.CharField(max_length=20, choices=ModerationLayer.choices)
    reason = models.TextField()

    class Meta:
        constraints = [choices_check("layer", ModerationLayer, name="ck_moderation_layer")]
