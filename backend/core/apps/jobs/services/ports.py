from collections.abc import Sequence
from dataclasses import dataclass
from enum import StrEnum
from typing import Protocol
from uuid import UUID

from apps.entities.services import Entity


class TextExtension(StrEnum):
    """Length the user asks for; the engine maps it to a word range (FR-011)."""

    SYNOPSIS = "synopsis"
    SCENE = "scene"
    CHRONICLE = "chronicle"


@dataclass(frozen=True)
class Citation:
    document_id: UUID
    chunk_text: str
    similarity_score: float


@dataclass(frozen=True)
class TextResult:
    content: str
    citations: Sequence[Citation]  # most relevant first


class EnginePort(Protocol):
    """What text generation needs from the AI engine."""

    def generate_text(
        self, *, project_id: UUID, entity: Entity, category: str, extension: TextExtension
    ) -> TextResult:
        """Generate text with citations. Raises ExternalServiceError if the engine fails."""
        ...
