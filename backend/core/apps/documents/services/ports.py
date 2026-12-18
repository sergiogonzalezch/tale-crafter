from typing import Protocol
from uuid import UUID


class EnginePort(Protocol):
    """What documents need from the AI engine."""

    def index_document(self, *, project_id: UUID, document_id: UUID, storage_path: str) -> None:
        """Index a stored file. Raises ExternalServiceError if the engine fails."""
        ...


class StoragePort(Protocol):
    def save(self, *, path: str, data: bytes) -> None: ...
