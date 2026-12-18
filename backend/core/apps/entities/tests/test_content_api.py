import pytest

from apps.entities.models import Entity
from apps.jobs.models import GeneratedText, GenerationJob

URL = "/api/v1/contents/"


@pytest.fixture
def promote(api, project):
    entity = Entity.objects.create(project=project, entity_type="character", name="Aria")
    job = GenerationJob.objects.create(entity=entity, modality="text_rag")

    def _promote():
        text = GeneratedText.objects.create(job=job, category="lore", content="Érase")
        response = api.post(URL, {"generated_text_id": str(text.id)})
        assert response.status_code == 201
        return response.json()

    return _promote


def test_content_life_cycle(api, promote):
    first, second = promote(), promote()
    detail = f"{URL}{first['id']}/"
    assert (first["state"], first["body"]) == ("pending", "Érase")
    assert api.patch(detail, {"body": "Nuevo"}).json()["body"] == "Nuevo"
    assert api.post(f"{detail}confirm/").json()["state"] == "confirmed"
    discarded = api.get(URL, {"state": "discarded", "entity_id": first["entity_id"]})
    assert [c["id"] for c in discarded.json()["results"]] == [second["id"]]
    assert api.post(f"{detail}confirm/").status_code == 409
    assert api.post(f"{detail}discard/").json()["state"] == "discarded"
