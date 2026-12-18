import pytest

URL = "/api/v1/entities/"


@pytest.fixture
def create(api, project):
    def _create(**values):
        data = {"project_id": str(project.id), "entity_type": "character", "name": "Aria"}
        return api.post(URL, data | values)

    return _create


def names(response):
    assert response.status_code == 200
    return {entity["name"] for entity in response.json()["results"]}


def test_entity_crud(api, create):
    created = create(tags=["norte"], role_or_title="Reina")
    assert created.status_code == 201
    detail = f"{URL}{created.json()['id']}/"
    updated = api.patch(detail, {"summary": "Gobierna", "role_or_title": ""})
    assert updated.json() == created.json() | {"summary": "Gobierna", "role_or_title": ""}
    assert api.get(detail).json() == updated.json()
    assert api.delete(detail).status_code == 204
    assert names(api.get(URL)) == set()


def test_list_filters(api, create, project):
    create(tags=["montaña", "norte"])
    create(name="Torre", entity_type="location", tags=["montañas"])
    assert names(api.get(URL, {"entity_type": "location"})) == {"Torre"}
    assert names(api.get(URL, {"tag": "montaña"})) == {"Aria"}
    assert names(api.get(URL, {"q": "tor"})) == {"Torre"}
    assert names(api.get(URL, {"project_id": project.id})) == {"Aria", "Torre"}
    assert api.get(URL, {"entity_type": "spaceship"}).status_code == 400


def test_update_validates_name(api, create):
    create(name="Torre")
    detail = f"{URL}{create().json()['id']}/"
    assert api.patch(detail, {"name": "Torre"}).status_code == 409
    assert api.patch(detail, {"name": " "}).status_code == 400


def test_create_rejects_unknown_type(create):
    assert create(entity_type="spaceship").status_code == 400
