from uuid import uuid4

URL = "/api/v1/projects/"


def test_project_crud(api):
    created = api.post(URL, {"name": "Mundo"})
    assert created.status_code == 201
    assert set(created.json()) == {"id", "name", "created_at"}
    detail = f"{URL}{created.json()['id']}/"
    assert api.get(detail).json() == created.json()
    assert api.patch(detail, {"name": "Otro"}).json()["name"] == "Otro"
    assert api.delete(detail).status_code == 204
    assert api.get(detail).status_code == 404


def test_list_is_paginated_and_searchable(api):
    for name in ("Norte", "Sur", "Noroeste"):
        api.post(URL, {"name": name})
    page = api.get(URL, {"page_size": 2}).json()
    assert (page["count"], len(page["results"])) == (3, 2)
    assert {p["name"] for p in api.get(URL, {"q": "nor"}).json()["results"]} == {
        "Norte",
        "Noroeste",
    }


def test_errors_share_one_format(api, project):
    duplicate = api.post(URL, {"name": project.name})
    assert duplicate.status_code == 409
    assert duplicate.json() == {
        "error": {
            "code": "conflict",
            "message": "Ya existe un proyecto con ese nombre",
            "details": {"name": project.name},
        }
    }
    invalid = api.post(URL, {})
    assert (invalid.status_code, invalid.json()["error"]["code"]) == (400, "invalid")
    assert "name" in invalid.json()["error"]["details"]
    for missing in (api.get(f"{URL}{uuid4()}/"), api.delete(f"{URL}{uuid4()}/")):
        assert (missing.status_code, missing.json()["error"]["code"]) == (404, "not_found")


def test_rename_to_existing_name_conflicts(api, project):
    other = api.post(URL, {"name": "Otro"}).json()
    assert api.patch(f"{URL}{other['id']}/", {"name": project.name}).status_code == 409
