from django.db import models

from apps.common.models.constraints import choices_check
from apps.common.models.mixins import TimestampedModel, UUIDModel
from apps.common.models.soft_delete import SoftDeleteModel
from apps.common.models.text_category import TextCategory


class ContentState(models.TextChoices):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    DISCARDED = "discarded"


class EntityContent(UUIDModel, TimestampedModel, SoftDeleteModel):
    State = ContentState

    entity = models.ForeignKey("entities.Entity", on_delete=models.CASCADE, related_name="contents")
    # One content per generated text at most (BR-004); the user's copy outlives its origin.
    generated_text = models.OneToOneField(
        "jobs.GeneratedText", on_delete=models.SET_NULL, null=True, related_name="+"
    )
    category = models.CharField(max_length=30, choices=TextCategory.choices)
    body = models.TextField()
    state = models.CharField(
        max_length=20, choices=ContentState.choices, default=ContentState.PENDING
    )
    edited_at = models.DateTimeField(null=True, blank=True)
    confirmed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["entity", "category"],
                condition=models.Q(state="confirmed", is_deleted=False),
                name="uq_entity_content_confirmed",
            ),
            choices_check("category", TextCategory, name="ck_entity_content_category"),
            choices_check("state", ContentState, name="ck_entity_content_state"),
        ]
