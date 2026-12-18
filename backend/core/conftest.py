import pytest

from apps.projects.services import ProjectService
from apps.users.models import User


@pytest.fixture
def owner(db):
    return User.objects.create_user(username="owner")


@pytest.fixture
def stranger(db):
    return User.objects.create_user(username="stranger")


@pytest.fixture
def project(owner):
    return ProjectService().create(owner_id=owner.id, name="Mundo")
