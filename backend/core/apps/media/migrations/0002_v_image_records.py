from django.db import migrations

CREATE_VIEW = """
CREATE VIEW v_image_records AS
SELECT
    asset.id AS media_asset_id,
    asset.job_id AS job_id,
    entity.id AS entity_id,
    entity.project_id AS project_id,
    job.prompt AS prompt,
    asset.storage_path AS storage_path,
    asset.mime_type AS mime_type,
    asset.file_size_bytes AS file_size_bytes,
    asset.created_at AS created_at
FROM media_mediaasset AS asset
JOIN jobs_generationjob AS job ON job.id = asset.job_id
JOIN entities_entity AS entity ON entity.id = job.entity_id
WHERE asset.media_type = 'image' AND NOT entity.is_deleted
"""


class Migration(migrations.Migration):
    dependencies = [("media", "0001_initial")]

    operations = [migrations.RunSQL(CREATE_VIEW, reverse_sql="DROP VIEW v_image_records")]
