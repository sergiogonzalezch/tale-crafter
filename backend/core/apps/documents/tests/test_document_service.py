import pytest

from apps.common.errors import NotFound, ValidationFailed
from apps.documents.models import Document
from apps.documents.services import DocumentService
from apps.jobs.tests.fakes import FakeEngine
from apps.projects.services import ProjectService


def register(engine, owner, project, file_type="md"):
    return DocumentService(engine=engine, projects=ProjectService()).register(
        owner_id=owner.id,
        project_id=project.id,
        filename=f"lore.{file_type}",
        file_type=file_type,
        storage_path=f"lore.{file_type}",
    )


def test_register_indexes_document(owner, project):
    engine = FakeEngine()
    document = register(engine, owner, project)
    document.refresh_from_db()
    assert document.status == Document.Status.INDEXED
    assert engine.indexed == {project.id: [document.id]}


def test_register_marks_failed_when_engine_is_down(owner, project):
    document = register(FakeEngine(fails=True), owner, project)
    document.refresh_from_db()
    assert document.status == Document.Status.FAILED


def test_register_rejects_unsupported_type(owner, project):
    with pytest.raises(ValidationFailed):
        register(FakeEngine(), owner, project, file_type="exe")
    assert not Document.objects.exists()


def test_register_rejects_project_of_another_owner(stranger, project):
    with pytest.raises(NotFound):
        register(FakeEngine(), stranger, project)
    assert not Document.objects.exists()
