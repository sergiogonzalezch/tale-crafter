"""Rules every endpoint of the API must respect."""

from pathlib import Path

import pytest
from django.core.management import call_command
from django.forms.models import model_to_dict

from apps.documents.models import Document
from apps.entities.models import Entity, EntityContent
from apps.jobs.models import GeneratedText, GenerationJob

RESOURCES = ["projects", "documents", "entities", "contents"]
OPENAPI_FILE = Path(__file__).parents[5] / "docs" / "api" / "openapi.yaml"


@pytest.fixture
def records(project):
    entity = Entity.objects.create(project=project, entity_type="character", name="Aria")
    job = GenerationJob.objects.create(entity=entity, modality="text_rag")
    return {
        "projects": project,
        "entities": entity,
        "documents": Document.objects.create(
            project=project, filename="a.md", file_type="md", storage_path="a"
        ),
        "contents": EntityContent.objects.create(entity=entity, category="lore", body="b"),
        "text": GeneratedText.objects.create(job=job, category="lore", content="c"),
    }


@pytest.mark.parametrize("resource", RESOURCES)
def test_stranger_cannot_read(api, stranger_api, records, resource):
    url = f"/api/v1/{resource}/"
    detail = f"{url}{records[resource].id}/"
    assert (api.get(url).json()["count"], api.get(detail).status_code) == (1, 200)
    assert stranger_api.get(url).json()["count"] == 0
    assert stranger_api.get(detail).status_code == 404


def test_stranger_cannot_write(stranger_api, records):
    project, entity, content = (
        f"/api/v1/{name}/{records[name].id}/" for name in ("projects", "entities", "contents")
    )
    new_entity = {
        "project_id": str(records["projects"].id),
        "entity_type": "item",
        "name": "Espada",
    }
    before = {name: model_to_dict(record) for name, record in records.items()}
    responses = [
        stranger_api.patch(project, {"name": "x"}),
        stranger_api.delete(project),
        stranger_api.post("/api/v1/entities/", new_entity),
        stranger_api.patch(entity, {"name": "x"}),
        stranger_api.delete(entity),
        stranger_api.post("/api/v1/contents/", {"generated_text_id": str(records["text"].id)}),
        stranger_api.patch(content, {"body": "x"}),
        stranger_api.post(f"{content}confirm/"),
        stranger_api.post(f"{content}discard/"),
    ]
    assert [response.status_code for response in responses] == [404] * len(responses)
    for record in records.values():
        record.refresh_from_db()
    assert {name: model_to_dict(record) for name, record in records.items()} == before
    assert (Entity.objects.count(), EntityContent.objects.count()) == (1, 1)


@pytest.mark.parametrize("resource", RESOURCES)
def test_anonymous_is_rejected(client, db, resource):
    response = client.get(f"/api/v1/{resource}/")
    assert response.status_code == 403
    assert set(response.json()) == {"error"}


def test_schema_is_public(client):
    response = client.get("/api/schema/")
    assert response.status_code == 200
    assert b"/api/v1/projects/" in response.content


def test_published_schema_is_up_to_date(tmp_path):
    """If this fails, run `make schema` and review the change of contract."""
    generated = tmp_path / "openapi.yaml"
    call_command("spectacular", file=str(generated), validate=True, fail_on_warn=True)
    assert generated.read_text("utf-8") == OPENAPI_FILE.read_text("utf-8")
