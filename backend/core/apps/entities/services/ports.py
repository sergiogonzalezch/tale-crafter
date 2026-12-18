from dataclasses import dataclass
from typing import Protocol
from uuid import UUID


@dataclass(frozen=True)
class SourceText:
    id: UUID
    entity_id: UUID
    category: str
    content: str


class SourceTextPort(Protocol):
    """Where contents get generated texts from, without depending on the jobs app."""

    def get_source_text(self, *, owner_id: UUID, generated_text_id: UUID) -> SourceText:
        """Raises NotFound if the text does not exist or belongs to someone else."""
        ...
