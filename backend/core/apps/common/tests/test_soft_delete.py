import pytest

from apps.common.errors import NotFound
from apps.documents.models import Document
from apps.entities.models import Entity
from apps.entities.services import EntityService
from apps.projects.models import Project
from apps.projects.services import ProjectService


@pytest.fixture
def entity(project):
    return Entity.objects.create(project=project, entity_type="character", name="Aria")


def test_delete_project_hides_it_and_its_descendants(owner, project, entity):
    Document.objects.create(project=project, filename="a", file_type="md", storage_path="a")
    ProjectService().delete(owner_id=owner.id, project_id=project.id)
    with pytest.raises(NotFound):
        ProjectService().get_owned(owner_id=owner.id, project_id=project.id)
    deleted_at = Project.all_objects.get().deleted_at
    assert deleted_at is not None
    for model in (Project, Document, Entity):
        assert not model.objects.exists()
        record = model.all_objects.get()
        assert (record.is_deleted, record.deleted_at) == (True, deleted_at)


def test_delete_entity_keeps_project_and_frees_its_name(owner, project, entity):
    service = EntityService(projects=ProjectService())
    service.delete(owner_id=owner.id, entity_id=entity.id)
    replacement = service.create(
        owner_id=owner.id, project_id=project.id, entity_type="item", name=entity.name
    )
    assert list(project.entities.all()) == [replacement]


def test_deleted_project_name_can_be_reused(owner, project):
    ProjectService().delete(owner_id=owner.id, project_id=project.id)
    assert ProjectService().create(owner_id=owner.id, name=project.name).id != project.id


def test_delete_rejects_records_of_another_owner(stranger, project, entity):
    with pytest.raises(NotFound):
        ProjectService().delete(owner_id=stranger.id, project_id=project.id)
    with pytest.raises(NotFound):
        EntityService(projects=ProjectService()).delete(owner_id=stranger.id, entity_id=entity.id)
    assert Project.objects.exists() and Entity.objects.exists()
