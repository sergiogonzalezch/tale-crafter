import pytest

from apps.common.errors import Conflict, NotFound, ValidationFailed
from apps.entities.services import EntityService, is_allowed
from apps.projects.services import ProjectService


@pytest.fixture
def service():
    return EntityService(projects=ProjectService())


def create(service, owner, project, entity_type="character", name="Aria"):
    return service.create(
        owner_id=owner.id, project_id=project.id, entity_type=entity_type, name=name
    )


def test_get_owned_returns_created_entity(service, owner, project):
    entity = create(service, owner, project)
    assert service.get_owned(owner_id=owner.id, entity_id=entity.id) == entity


def test_create_stores_optional_details(service, owner, project):
    entity = service.create(
        owner_id=owner.id,
        project_id=project.id,
        entity_type="character",
        name="Aria",
        role_or_title="Reina",
        tags=["norte"],
        summary="Gobierna el norte",
    )
    entity.refresh_from_db()
    assert (entity.role_or_title, entity.tags, entity.summary) == (
        "Reina",
        ["norte"],
        "Gobierna el norte",
    )


def test_create_rejects_duplicate_name_in_project(service, owner, project):
    create(service, owner, project)
    with pytest.raises(Conflict):
        create(service, owner, project, entity_type="item")


@pytest.mark.parametrize("invalid", [{"entity_type": "spaceship"}, {"name": " "}])
def test_create_rejects_invalid_data(service, owner, project, invalid):
    with pytest.raises(ValidationFailed):
        create(service, owner, project, **invalid)


def test_create_rejects_project_of_another_owner(service, stranger, project):
    with pytest.raises(NotFound):
        create(service, stranger, project)


def test_get_owned_hides_entity_from_stranger(service, owner, stranger, project):
    entity = create(service, owner, project)
    with pytest.raises(NotFound):
        service.get_owned(owner_id=stranger.id, entity_id=entity.id)


@pytest.mark.parametrize(
    ("entity_type", "category", "expected"),
    [
        ("character", "backstory", True),
        ("location", "backstory", False),
        ("location", "scene", True),
        ("item", "scene", False),
        ("item", "lore", True),
        ("character", "unknown", False),
    ],
)
def test_is_allowed_depends_on_entity_type(entity_type, category, expected):
    assert is_allowed(entity_type=entity_type, category=category) is expected
