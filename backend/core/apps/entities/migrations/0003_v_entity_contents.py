from django.db import migrations

CREATE_VIEW = """
CREATE VIEW v_entity_contents AS
SELECT
    content.id AS content_id,
    content.entity_id AS entity_id,
    entity.project_id AS project_id,
    content.generated_text_id AS generated_text_id,
    content.category AS category,
    content.state AS state,
    content.body AS body,
    content.created_at AS created_at,
    content.edited_at AS edited_at,
    content.confirmed_at AS confirmed_at
FROM entities_entitycontent AS content
JOIN entities_entity AS entity ON entity.id = content.entity_id
WHERE NOT content.is_deleted AND NOT entity.is_deleted
"""


class Migration(migrations.Migration):
    dependencies = [("entities", "0002_entity_content")]

    operations = [migrations.RunSQL(CREATE_VIEW, reverse_sql="DROP VIEW v_entity_contents")]
