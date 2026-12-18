import pytest
from rest_framework.test import APIClient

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


def client_for(user) -> APIClient:
    client = APIClient()
    client.force_authenticate(user)
    return client


@pytest.fixture
def api(owner):
    return client_for(owner)


@pytest.fixture
def stranger_api(stranger):
    return client_for(stranger)
