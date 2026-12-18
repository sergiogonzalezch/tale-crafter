from uuid import UUID

from django.db import transaction

from apps.common.errors import NotFound, ValidationFailed
from apps.entities.services import EntityService, SourceText, is_allowed
from apps.jobs.models import GeneratedText, GenerationJob, RagCitation

from .ports import EnginePort, TextExtension, TextResult


class TextGenerationService:
    def __init__(self, *, engine: EnginePort, entities: EntityService):
        self._engine = engine
        self._entities = entities

    def generate(
        self, *, owner_id: UUID, entity_id: UUID, category: str, extension: TextExtension
    ) -> GeneratedText:
        entity = self._entities.get_owned(owner_id=owner_id, entity_id=entity_id)
        if not is_allowed(entity_type=entity.entity_type, category=category):
            raise ValidationFailed(
                "Categoría no válida para este tipo de entidad",
                entity_type=entity.entity_type,
                category=category,
            )
        if extension not in TextExtension:
            raise ValidationFailed("Extensión de texto no soportada", extension=extension)
        job = GenerationJob.objects.create(
            entity=entity,
            modality=GenerationJob.Modality.TEXT_RAG,
            status=GenerationJob.Status.PROCESSING,
            parameters={"category": category, "extension": extension},
        )
        try:
            result = self._engine.generate_text(
                project_id=entity.project_id,
                entity=entity,
                category=category,
                extension=TextExtension(extension),
            )
            return self._complete(job=job, category=category, result=result)
        except Exception as error:
            # Whatever went wrong, never leave the job stuck in `processing`.
            job.status = GenerationJob.Status.FAILED
            job.error_message = str(error)
            job.save(update_fields=["status", "error_message"])
            raise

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

    @transaction.atomic
    def _complete(self, *, job: GenerationJob, category: str, result: TextResult) -> GeneratedText:
        text = GeneratedText.objects.create(job=job, category=category, content=result.content)
        RagCitation.objects.bulk_create(
            RagCitation(
                generated_text=text,
                document_id=citation.document_id,
                chunk_text=citation.chunk_text,
                similarity_score=citation.similarity_score,
                rank_order=rank,
            )
            for rank, citation in enumerate(result.citations, start=1)
        )
        job.status = GenerationJob.Status.COMPLETED
        job.save(update_fields=["status"])
        return text
