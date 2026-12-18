from apps.documents.models import Document

URL = "/api/v1/documents/"


def test_documents_are_listed_without_internal_path(api, project):
    for filename, status in (("a.md", "indexed"), ("b.pdf", "failed")):
        Document.objects.create(
            project=project,
            filename=filename,
            file_type=filename[2:],
            storage_path="internal/path",
            status=status,
        )
    results = api.get(URL, {"status": "failed", "project_id": project.id}).json()["results"]
    assert [d["filename"] for d in results] == ["b.pdf"]
    assert set(results[0]) == {
        "id",
        "project_id",
        "filename",
        "file_type",
        "status",
        "created_at",
    }
    assert api.get(f"{URL}{results[0]['id']}/").json() == results[0]


def test_documents_cannot_be_created_yet(api):
    assert api.post(URL, {}).status_code == 405
