from django.db import models

from apps.common.models.constraints import choices_check
from apps.common.models.mixins import TimestampedModel, UUIDModel
from apps.common.models.text_category import TextCategory


class GeneratedText(UUIDModel, TimestampedModel):
    """Append-only: editable copies live in EntityContent (phase 3)."""

    job = models.ForeignKey("jobs.GenerationJob", on_delete=models.CASCADE, related_name="texts")
    category = models.CharField(max_length=30, choices=TextCategory.choices)
    content = models.TextField()

    class Meta:
        constraints = [choices_check("category", TextCategory, name="ck_generated_text_category")]
