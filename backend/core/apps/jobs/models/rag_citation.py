from django.db import models

from apps.common.models.mixins import UUIDModel


class RagCitation(UUIDModel):
    generated_text = models.ForeignKey(
        "jobs.GeneratedText", on_delete=models.CASCADE, related_name="citations"
    )
    # Soft reference, not a foreign key: citations outlive deleted documents (BR-006).
    document_id = models.UUIDField()
    chunk_text = models.TextField()
    similarity_score = models.FloatField()
    rank_order = models.PositiveIntegerField()

    class Meta:
        ordering = ["rank_order"]
