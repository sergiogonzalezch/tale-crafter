from uuid import UUID

from apps.common.errors import NotFound
from apps.entities.services import SourceText
from apps.jobs.models import GeneratedText


class SourceTextService:
    """Implements the SourceTextPort of the entities app."""

    def get_source_text(self, *, owner_id: UUID, generated_text_id: UUID) -> SourceText:
        text = (
            GeneratedText.objects.select_related("job")
            .filter(id=generated_text_id, job__entity__project__owner_id=owner_id)
            .filter(job__entity__is_deleted=False)
            .first()
        )
        if text is None:
            raise NotFound("Texto generado no encontrado", generated_text_id=generated_text_id)
        return SourceText(
            id=text.id,
            entity_id=text.job.entity_id,
            category=text.category,
            content=text.content,
        )
