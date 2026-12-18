from collections.abc import Sequence
from uuid import UUID

from django.db import IntegrityError, transaction

from apps.common.errors import Conflict, NotFound, ValidationFailed
from apps.entities.models import Entity
from apps.projects.services import ProjectService


class EntityService:
    def __init__(self, *, projects: ProjectService):
        self._projects = projects

    def create(
        self,
        *,
        owner_id: UUID,
        project_id: UUID,
        entity_type: str,
        name: str,
        role_or_title: str = "",
        tags: Sequence[str] = (),
        summary: str = "",
    ) -> Entity:
        project = self._projects.get_owned(owner_id=owner_id, project_id=project_id)
        if entity_type not in Entity.Type.values:
            raise ValidationFailed("Tipo de entidad no soportado", entity_type=entity_type)
        return self._save(
            Entity(project=project, entity_type=entity_type),
            name=name,
            role_or_title=role_or_title,
            tags=list(tags),
            summary=summary,
        )

    def update(
        self,
        *,
        owner_id: UUID,
        entity_id: UUID,
        name: str | None = None,
        role_or_title: str | None = None,
        tags: Sequence[str] | None = None,
        summary: str | None = None,
    ) -> Entity:
        """Change the given details. The type is fixed: it decides the allowed categories."""
        entity = self.get_owned(owner_id=owner_id, entity_id=entity_id)
        changes = {
            "name": name,
            "role_or_title": role_or_title,
            "tags": None if tags is None else list(tags),
            "summary": summary,
        }
        return self._save(entity, **{k: v for k, v in changes.items() if v is not None})

    def get_owned(self, *, owner_id: UUID, entity_id: UUID) -> Entity:
        entity = Entity.objects.filter(id=entity_id, project__owner_id=owner_id).first()
        if entity is None:
            raise NotFound("Entidad no encontrada", entity_id=entity_id)
        return entity

    def delete(self, *, owner_id: UUID, entity_id: UUID) -> None:
        self.get_owned(owner_id=owner_id, entity_id=entity_id).soft_delete()

    @staticmethod
    def _save(entity: Entity, **values) -> Entity:
        for field, value in values.items():
            setattr(entity, field, value)
        entity.name = entity.name.strip()
        if not entity.name:
            raise ValidationFailed("El nombre de la entidad es obligatorio")
        try:
            with transaction.atomic():
                entity.save()
        except IntegrityError as error:
            raise Conflict("Ya existe una entidad con ese nombre", name=entity.name) from error
        return entity
