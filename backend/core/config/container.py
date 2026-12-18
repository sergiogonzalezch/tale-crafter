"""The only place that builds services with their concrete dependencies."""

from functools import lru_cache

from apps.entities.services import ContentService, EntityService
from apps.jobs.services import SourceTextService
from apps.projects.services import ProjectService


@lru_cache
def project_service() -> ProjectService:
    return ProjectService()


@lru_cache
def entity_service() -> EntityService:
    return EntityService(projects=project_service())


@lru_cache
def content_service() -> ContentService:
    return ContentService(texts=SourceTextService())
