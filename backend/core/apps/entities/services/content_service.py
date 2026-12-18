from uuid import UUID

from django.db import transaction
from django.utils import timezone

from apps.common.errors import Conflict, NotFound, ValidationFailed
from apps.entities.models import Entity, EntityContent

from .ports import SourceTextPort

MAX_PENDING_PER_CATEGORY = 5

State = EntityContent.State


class ContentService:
    """Life cycle of editable contents: at most one is confirmed per entity and category."""

    def __init__(self, *, texts: SourceTextPort):
        self._texts = texts

    @transaction.atomic
    def promote(self, *, owner_id: UUID, generated_text_id: UUID) -> EntityContent:
        text = self._texts.get_source_text(owner_id=owner_id, generated_text_id=generated_text_id)
        self._lock_entity(id=text.entity_id)
        if EntityContent.all_objects.filter(generated_text_id=text.id).exists():
            raise Conflict("Este texto ya se convirtió en contenido", generated_text_id=text.id)
        pending = self._pending(entity_id=text.entity_id, category=text.category)
        if pending.count() >= MAX_PENDING_PER_CATEGORY:
            raise Conflict(
                f"Ya hay {MAX_PENDING_PER_CATEGORY} contenidos pendientes en esta categoría",
                category=text.category,
            )
        return EntityContent.objects.create(
            entity_id=text.entity_id,
            generated_text_id=text.id,
            category=text.category,
            body=text.content,
        )

    @transaction.atomic
    def edit(self, *, owner_id: UUID, content_id: UUID, body: str) -> EntityContent:
        content = self._get_in_state(owner_id, content_id, State.PENDING, State.CONFIRMED)
        if not body.strip():
            raise ValidationFailed("El contenido no puede estar vacío")
        content.body = body
        content.edited_at = timezone.now()
        content.save(update_fields=["body", "edited_at"])
        return content

    @transaction.atomic
    def confirm(self, *, owner_id: UUID, content_id: UUID) -> EntityContent:
        """Make this the confirmed content, replacing the current one if any.

        Confirming a discarded content is how the user recovers it.
        """
        content = self._get_in_state(owner_id, content_id, State.PENDING, State.DISCARDED)
        EntityContent.objects.filter(
            entity_id=content.entity_id, category=content.category
        ).exclude(id=content.id).update(state=State.DISCARDED)
        content.state = State.CONFIRMED
        content.confirmed_at = timezone.now()
        content.save(update_fields=["state", "confirmed_at"])
        return content

    @transaction.atomic
    def discard(self, *, owner_id: UUID, content_id: UUID) -> EntityContent:
        content = self._get_in_state(owner_id, content_id, State.PENDING, State.CONFIRMED)
        content.state = State.DISCARDED
        content.save(update_fields=["state"])
        return content

    def _get_in_state(self, owner_id: UUID, content_id: UUID, *allowed: str) -> EntityContent:
        self._lock_entity(contents__id=content_id, project__owner_id=owner_id)
        content = EntityContent.objects.filter(id=content_id).first()
        if content is None:
            raise NotFound("Contenido no encontrado", content_id=content_id)
        if content.state not in allowed:
            raise Conflict("El estado del contenido no permite esta acción", state=content.state)
        return content

    @staticmethod
    def _lock_entity(**lookup) -> None:
        # Serializes changes to the contents of one entity, so that concurrent requests
        # cannot exceed the pending limit or confirm two siblings at once.
        if not Entity.objects.select_for_update(of=("self",)).filter(**lookup).first():
            raise NotFound("Contenido no encontrado")

    @staticmethod
    def _pending(*, entity_id: UUID, category: str):
        return EntityContent.objects.filter(
            entity_id=entity_id, category=category, state=State.PENDING
        )
