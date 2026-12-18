import pytest

from apps.common.errors import Conflict, NotFound, ValidationFailed
from apps.projects.services import ProjectService


def test_get_owned_returns_created_project(owner, project):
    assert ProjectService().get_owned(owner_id=owner.id, project_id=project.id) == project


def test_create_rejects_duplicate_name_for_same_owner(owner, project):
    with pytest.raises(Conflict):
        ProjectService().create(owner_id=owner.id, name=f" {project.name} ")


def test_create_allows_same_name_for_another_owner(stranger, project):
    other = ProjectService().create(owner_id=stranger.id, name=project.name)
    assert other.owner_id == stranger.id


def test_create_rejects_blank_name(owner):
    with pytest.raises(ValidationFailed):
        ProjectService().create(owner_id=owner.id, name="  ")


def test_get_owned_hides_project_from_stranger(stranger, project):
    with pytest.raises(NotFound):
        ProjectService().get_owned(owner_id=stranger.id, project_id=project.id)
