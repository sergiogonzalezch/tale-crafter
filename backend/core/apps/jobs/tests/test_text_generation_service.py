from uuid import uuid4

import pytest
from django.db import IntegrityError

from apps.common.errors import ExternalServiceError, NotFound, ValidationFailed
from apps.entities.services import EntityService
from apps.jobs.models import GeneratedText, GenerationJob
from apps.jobs.services import TextGenerationService
from apps.jobs.services.ports import Citation, TextResult
from apps.jobs.tests.fakes import FakeEngine
from apps.projects.services import ProjectService


@pytest.fixture
def entities():
    return EntityService(projects=ProjectService())


@pytest.fixture
def location(entities, owner, project):
    return entities.create(
        owner_id=owner.id, project_id=project.id, entity_type="location", name="Torre"
    )


def test_generate_rejects_category_before_creating_job(entities, owner, location):
    service = TextGenerationService(engine=FakeEngine(), entities=entities)
    with pytest.raises(ValidationFailed):
        service.generate(
            owner_id=owner.id, entity_id=location.id, category="backstory", extension="medium"
        )
    assert not GenerationJob.objects.exists()


def test_generate_rejects_entity_of_another_owner(entities, stranger, location):
    service = TextGenerationService(engine=FakeEngine(), entities=entities)
    with pytest.raises(NotFound):
        service.generate(
            owner_id=stranger.id, entity_id=location.id, category="lore", extension="medium"
        )
    assert not GenerationJob.objects.exists()


def test_generate_marks_job_failed_when_engine_is_down(entities, owner, location):
    service = TextGenerationService(engine=FakeEngine(fails=True), entities=entities)
    with pytest.raises(ExternalServiceError):
        service.generate(
            owner_id=owner.id, entity_id=location.id, category="lore", extension="medium"
        )
    job = GenerationJob.objects.get()
    assert (job.status, job.error_message) == (GenerationJob.Status.FAILED, "engine is down")


def test_generate_rolls_back_text_when_citations_cannot_be_saved(entities, owner, location):
    class BrokenCitationEngine(FakeEngine):
        def generate_text(self, **kwargs):
            citation = Citation(document_id=uuid4(), chunk_text=None, similarity_score=0.5)
            return TextResult(content="text", citations=[citation])

    service = TextGenerationService(engine=BrokenCitationEngine(), entities=entities)
    with pytest.raises(IntegrityError):
        service.generate(
            owner_id=owner.id, entity_id=location.id, category="lore", extension="medium"
        )
    assert not GeneratedText.objects.exists()
    assert GenerationJob.objects.get().status == GenerationJob.Status.FAILED


def test_generate_rejects_unknown_extension(entities, owner, location):
    service = TextGenerationService(engine=FakeEngine(), entities=entities)
    with pytest.raises(ValidationFailed):
        service.generate(
            owner_id=owner.id, entity_id=location.id, category="lore", extension="novel"
        )
    assert not GenerationJob.objects.exists()


@pytest.mark.parametrize(
    ("category", "allowed"),
    [
        ("backstory", {"short", "medium", "long"}),
        ("appearance", {"short"}),
        ("scene", {"medium", "long"}),
        ("lore", {"short", "medium", "long"}),
    ],
)
@pytest.mark.parametrize("extension", ["short", "medium", "long"])
def test_generate_accepts_only_extensions_of_the_category(
    entities, owner, project, category, allowed, extension
):
    character = entities.create(
        owner_id=owner.id, project_id=project.id, entity_type="character", name="Aria"
    )
    service = TextGenerationService(engine=FakeEngine(), entities=entities)
    request = {
        "owner_id": owner.id,
        "entity_id": character.id,
        "category": category,
        "extension": extension,
    }
    if extension in allowed:
        assert service.generate(**request).category == category
    else:
        with pytest.raises(ValidationFailed):
            service.generate(**request)
        assert not GenerationJob.objects.exists()
