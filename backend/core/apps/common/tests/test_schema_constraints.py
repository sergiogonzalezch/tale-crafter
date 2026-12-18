"""Integrity rules enforced by the database itself, across apps."""

import pytest
from django.db import IntegrityError, connection, transaction

from apps.documents.models import Document
from apps.dossiers.models import Dossier, DossierSection
from apps.entities.models import Entity
from apps.jobs.models import GeneratedText, GenerationJob, ModerationLog
from apps.media.models import EntityAsset, MediaAsset


@pytest.fixture
def entity(project):
    return Entity.objects.create(project=project, entity_type="character", name="Aria")


@pytest.fixture
def job(entity):
    return GenerationJob.objects.create(entity=entity, modality="image_diffusion", prompt="p")


@pytest.fixture
def asset(job):
    return MediaAsset.objects.create(
        job=job, media_type="image", storage_path="a.png", mime_type="image/png", file_size_bytes=1
    )


def assert_rejected(create, **values):
    with pytest.raises(IntegrityError), transaction.atomic():
        create(**values)


def test_enumerated_columns_reject_unknown_values(project, entity, job, asset):
    document = {"project": project, "filename": "a", "file_type": "md", "storage_path": "a"}
    media = {"job": job, "storage_path": "a", "mime_type": "a", "file_size_bytes": 1}
    assert_rejected(Document.objects.create, status="x", **document)
    assert_rejected(Entity.objects.create, project=project, name="B", entity_type="x")
    assert_rejected(GenerationJob.objects.create, entity=entity, modality="x")
    assert_rejected(GenerationJob.objects.create, entity=entity, modality="text_rag", status="x")
    assert_rejected(GeneratedText.objects.create, job=job, content="c", category="x")
    assert_rejected(ModerationLog.objects.create, reason="r", layer="x")
    assert_rejected(MediaAsset.objects.create, media_type="x", **media)
    assert_rejected(EntityAsset.objects.create, entity=entity, media_asset=asset, role="x")


def test_asset_cannot_repeat_role_in_entity(entity, asset):
    EntityAsset.objects.create(entity=entity, media_asset=asset, role="avatar")
    EntityAsset.objects.create(entity=entity, media_asset=asset, role="gallery")
    assert_rejected(EntityAsset.objects.create, entity=entity, media_asset=asset, role="avatar")


def test_entity_has_at_most_one_dossier(entity):
    Dossier.objects.create(entity=entity)
    assert_rejected(Dossier.objects.create, entity=entity)


def test_private_dossiers_do_not_collide_on_share_token(project, entity):
    other = Entity.objects.create(project=project, entity_type="item", name="Espada")
    for owner_entity in (entity, other):
        Dossier.objects.create(entity=owner_entity)
    assert Dossier.objects.filter(share_token=None).count() == 2


def test_deleting_job_keeps_section_and_moderation_evidence(entity, job, asset):
    section = DossierSection.objects.create(
        dossier=Dossier.objects.create(entity=entity), section_title="t", featured_asset=asset
    )
    log = ModerationLog.objects.create(job_id=job.id, layer="output", reason="r")
    job_id = job.id
    job.delete()
    section.refresh_from_db()
    log.refresh_from_db()
    assert not MediaAsset.objects.exists()
    assert section.featured_asset is None
    assert log.job_id == job_id


def test_image_view_lists_images_of_live_entities(entity, asset):
    def prompts():
        with connection.cursor() as cursor:
            cursor.execute("SELECT prompt, storage_path FROM v_image_records")
            return cursor.fetchall()

    assert prompts() == [("p", "a.png")]
    entity.soft_delete()
    assert prompts() == []
