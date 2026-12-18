from uuid import uuid4

import pytest
from django.db import IntegrityError, connection, transaction

from apps.common.errors import Conflict, NotFound, ValidationFailed
from apps.entities.models import EntityContent
from apps.entities.services import ContentService, EntityService
from apps.jobs.models import GenerationJob
from apps.jobs.services import SourceTextService, TextExtension, TextGenerationService
from apps.jobs.tests.fakes import FakeEngine
from apps.projects.services import ProjectService

ACTIONS = {
    "edit": lambda service, **ids: service.edit(body="new body", **ids),
    "confirm": lambda service, **ids: service.confirm(**ids),
    "discard": lambda service, **ids: service.discard(**ids),
}


@pytest.fixture
def entities():
    return EntityService(projects=ProjectService())


@pytest.fixture
def texts(entities):
    return TextGenerationService(engine=FakeEngine(), entities=entities)


@pytest.fixture
def service():
    return ContentService(texts=SourceTextService())


@pytest.fixture
def entity(entities, owner, project):
    return entities.create(
        owner_id=owner.id, project_id=project.id, entity_type="character", name="Aria"
    )


@pytest.fixture
def generate(texts, owner, entity):
    def _generate(category="lore", target=entity):
        return texts.generate(
            owner_id=owner.id,
            entity_id=target.id,
            category=category,
            extension=TextExtension.MEDIUM,
        )

    return _generate


@pytest.fixture
def promote(service, owner, generate):
    def _promote(*args, **kwargs):
        text = generate(*args, **kwargs)
        return service.promote(owner_id=owner.id, generated_text_id=text.id)

    return _promote


def test_promote_copies_text_as_pending(service, owner, entity, generate):
    text = generate()
    content = service.promote(owner_id=owner.id, generated_text_id=text.id)
    content.refresh_from_db()
    assert (content.state, content.body, content.category) == ("pending", text.content, "lore")
    assert (content.entity_id, content.generated_text_id) == (entity.id, text.id)
    assert (content.edited_at, content.confirmed_at) == (None, None)


def test_promote_rejects_same_text_twice(service, owner, promote):
    content = promote()
    with pytest.raises(Conflict):
        service.promote(owner_id=owner.id, generated_text_id=content.generated_text_id)


def test_promote_limits_pending_per_category(service, owner, promote):
    contents = [promote() for _ in range(5)]
    with pytest.raises(Conflict):
        promote()
    promote("scene")
    service.discard(owner_id=owner.id, content_id=contents[0].id)
    assert promote().state == "pending"


@pytest.mark.parametrize(
    ("state", "action", "expected"),
    [
        ("pending", "edit", "pending"),
        ("pending", "confirm", "confirmed"),
        ("pending", "discard", "discarded"),
        ("confirmed", "edit", "confirmed"),
        ("confirmed", "confirm", None),
        ("confirmed", "discard", "discarded"),
        ("discarded", "edit", None),
        ("discarded", "confirm", "confirmed"),
        ("discarded", "discard", None),
    ],
)
def test_transition_depends_on_state(service, owner, promote, state, action, expected):
    content = promote()
    EntityContent.objects.update(state=state)
    ids = {"owner_id": owner.id, "content_id": content.id}
    if expected is None:
        with pytest.raises(Conflict):
            ACTIONS[action](service, **ids)
    else:
        ACTIONS[action](service, **ids)
    previous_body = content.body
    content.refresh_from_db()
    assert content.state == (expected or state)
    edited = action == "edit" and expected is not None
    assert content.body == ("new body" if edited else previous_body)
    assert (content.edited_at is not None) == edited
    assert (content.confirmed_at is not None) == (action == "confirm" and expected is not None)


def test_edit_does_not_change_generated_text(service, owner, promote):
    content = promote()
    original = content.generated_text.content
    service.edit(owner_id=owner.id, content_id=content.id, body="new body")
    content.generated_text.refresh_from_db()
    assert content.generated_text.content == original


def test_edit_rejects_blank_body(service, owner, promote):
    with pytest.raises(ValidationFailed):
        service.edit(owner_id=owner.id, content_id=promote().id, body="  ")


def test_confirm_discards_only_siblings_of_same_entity_and_category(
    service, entities, owner, project, promote
):
    other_entity = entities.create(
        owner_id=owner.id, project_id=project.id, entity_type="character", name="Bron"
    )
    previous = promote()
    service.confirm(owner_id=owner.id, content_id=previous.id)
    chosen, sibling = promote(), promote()
    other_category = promote("scene")
    elsewhere = promote(target=other_entity)

    service.confirm(owner_id=owner.id, content_id=chosen.id)

    states = dict(EntityContent.objects.values_list("id", "state"))
    assert states == {
        previous.id: "discarded",
        chosen.id: "confirmed",
        sibling.id: "discarded",
        other_category.id: "pending",
        elsewhere.id: "pending",
    }


def test_confirm_recovers_discarded_content_and_replaces_current(service, owner, promote):
    old = promote()
    service.edit(owner_id=owner.id, content_id=old.id, body="my version")
    service.confirm(owner_id=owner.id, content_id=old.id)
    current = promote()
    service.confirm(owner_id=owner.id, content_id=current.id)

    service.confirm(owner_id=owner.id, content_id=old.id)

    old.refresh_from_db()
    current.refresh_from_db()
    assert (old.state, old.body, current.state) == ("confirmed", "my version", "discarded")


def test_database_rejects_second_confirmed_content(promote):
    promote(), promote()
    with pytest.raises(IntegrityError), transaction.atomic():
        EntityContent.objects.update(state="confirmed")


@pytest.mark.parametrize("action", ACTIONS)
def test_actions_hide_content_from_stranger(service, stranger, promote, action):
    content = promote()
    for content_id in (content.id, uuid4()):
        with pytest.raises(NotFound):
            ACTIONS[action](service, owner_id=stranger.id, content_id=content_id)
    content.refresh_from_db()
    assert content.state == "pending"


def test_promote_hides_text_from_stranger(service, stranger, generate):
    with pytest.raises(NotFound):
        service.promote(owner_id=stranger.id, generated_text_id=generate().id)


def test_content_survives_deletion_of_its_job(promote):
    content = promote()
    GenerationJob.objects.all().delete()
    content.refresh_from_db()
    assert content.generated_text is None


def test_deleting_entity_hides_contents_and_texts(service, entities, owner, entity, promote):
    content = promote()
    entities.delete(owner_id=owner.id, entity_id=entity.id)
    assert not EntityContent.objects.exists()
    with pytest.raises(NotFound):
        service.confirm(owner_id=owner.id, content_id=content.id)
    with pytest.raises(NotFound):
        service.promote(owner_id=owner.id, generated_text_id=content.generated_text_id)


def test_content_view_lists_live_contents(entity, promote):
    def rows():
        with connection.cursor() as cursor:
            cursor.execute("SELECT category, state, body FROM v_entity_contents")
            return cursor.fetchall()

    content = promote()
    assert rows() == [("lore", "pending", content.body)]
    entity.soft_delete()
    assert rows() == []
