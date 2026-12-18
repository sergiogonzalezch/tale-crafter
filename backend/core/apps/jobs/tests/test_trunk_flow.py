from apps.documents.models import Document
from apps.documents.services import DocumentService
from apps.entities.services import EntityService
from apps.jobs.models import GenerationJob
from apps.jobs.services import TextExtension, TextGenerationService
from apps.jobs.tests.fakes import FakeEngine, FakeStorage
from apps.projects.services import ProjectService


def test_trunk_flow(owner):
    """Project -> documents -> entity -> text with citations, using only fakes."""
    engine, storage, projects = FakeEngine(), FakeStorage(), ProjectService()
    documents = DocumentService(engine=engine, projects=projects)
    entities = EntityService(projects=projects)
    texts = TextGenerationService(engine=engine, entities=entities)

    project = projects.create(owner_id=owner.id, name="Mundo")
    registered = []
    for filename in ("historia.md", "mapa.txt"):
        path = f"{project.id}/{filename}"
        storage.save(path=path, data=b"lore")
        registered.append(
            documents.register(
                owner_id=owner.id,
                project_id=project.id,
                filename=filename,
                file_type=filename.rsplit(".", 1)[1],
                storage_path=path,
            )
        )
    entity = entities.create(
        owner_id=owner.id, project_id=project.id, entity_type="character", name="Aria"
    )
    text = texts.generate(
        owner_id=owner.id,
        entity_id=entity.id,
        category="backstory",
        extension=TextExtension.SYNOPSIS,
    )

    assert set(storage.files) == {document.storage_path for document in registered}
    assert all(document.status == Document.Status.INDEXED for document in registered)
    text.refresh_from_db()
    assert (text.content, text.category) == ("synopsis backstory of Aria", "backstory")
    assert [(c.rank_order, c.document_id) for c in text.citations.all()] == [
        (1, registered[0].id),
        (2, registered[1].id),
    ]
    job = GenerationJob.objects.get()
    assert (job.id, job.entity_id) == (text.job_id, entity.id)
    assert job.status == GenerationJob.Status.COMPLETED
    assert job.parameters == {"category": "backstory", "extension": "synopsis"}
