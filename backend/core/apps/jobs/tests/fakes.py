"""In-memory fakes of the Core ports, shared by the service tests."""

from uuid import UUID

from apps.common.errors import ExternalServiceError
from apps.entities.services import Entity
from apps.jobs.services.ports import Citation, TextExtension, TextResult


class FakeEngine:
    """Implements the EnginePort of both documents and jobs."""

    def __init__(self, *, fails: bool = False):
        self.fails = fails
        self.indexed: dict[UUID, list[UUID]] = {}

    def index_document(self, *, project_id: UUID, document_id: UUID, storage_path: str) -> None:
        self._check_available()
        self.indexed.setdefault(project_id, []).append(document_id)

    def generate_text(
        self, *, project_id: UUID, entity: Entity, category: str, extension: TextExtension
    ) -> TextResult:
        self._check_available()
        citations = [
            Citation(document_id=document_id, chunk_text=f"chunk {n}", similarity_score=0.9 / n)
            for n, document_id in enumerate(self.indexed.get(project_id, []), start=1)
        ]
        return TextResult(content=f"{extension} {category} of {entity.name}", citations=citations)

    def _check_available(self) -> None:
        if self.fails:
            raise ExternalServiceError("engine is down")


class FakeStorage:
    def __init__(self):
        self.files: dict[str, bytes] = {}

    def save(self, *, path: str, data: bytes) -> None:
        self.files[path] = data
