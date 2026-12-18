from uuid import UUID

from django.db import IntegrityError, transaction

from apps.common.errors import Conflict, NotFound, ValidationFailed
from apps.projects.models import Project


class ProjectService:
    def create(self, *, owner_id: UUID, name: str) -> Project:
        return self._save(Project(owner_id=owner_id), name=name)

    def rename(self, *, owner_id: UUID, project_id: UUID, name: str) -> Project:
        return self._save(self.get_owned(owner_id=owner_id, project_id=project_id), name=name)

    def get_owned(self, *, owner_id: UUID, project_id: UUID) -> Project:
        # Someone else's project is reported as missing so its existence is not leaked.
        project = Project.objects.filter(id=project_id, owner_id=owner_id).first()
        if project is None:
            raise NotFound("Proyecto no encontrado", project_id=project_id)
        return project

    def delete(self, *, owner_id: UUID, project_id: UUID) -> None:
        self.get_owned(owner_id=owner_id, project_id=project_id).soft_delete()

    @staticmethod
    def _save(project: Project, *, name: str) -> Project:
        project.name = name.strip()
        if not project.name:
            raise ValidationFailed("El nombre del proyecto es obligatorio")
        try:
            with transaction.atomic():
                project.save()
        except IntegrityError as error:
            raise Conflict("Ya existe un proyecto con ese nombre", name=project.name) from error
        return project
