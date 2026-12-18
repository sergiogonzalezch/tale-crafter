from uuid import UUID

from apps.common.errors import ExternalServiceError, ValidationFailed
from apps.documents.models import Document
from apps.projects.services import ProjectService

from .ports import EnginePort

ALLOWED_TYPES = {"pdf", "md", "txt"}


class DocumentService:
    def __init__(self, *, engine: EnginePort, projects: ProjectService):
        self._engine = engine
        self._projects = projects

    def register(
        self, *, owner_id: UUID, project_id: UUID, filename: str, file_type: str, storage_path: str
    ) -> Document:
        """Register a stored file and index it; engine failures end in status `failed`."""
        project = self._projects.get_owned(owner_id=owner_id, project_id=project_id)
        if file_type not in ALLOWED_TYPES:
            raise ValidationFailed("Tipo de archivo no soportado", file_type=file_type)
        document = Document.objects.create(
            project=project, filename=filename, file_type=file_type, storage_path=storage_path
        )
        try:
            self._engine.index_document(
                project_id=project.id, document_id=document.id, storage_path=storage_path
            )
            document.status = Document.Status.INDEXED
        except ExternalServiceError:
            document.status = Document.Status.FAILED
        document.save(update_fields=["status"])
        return document
