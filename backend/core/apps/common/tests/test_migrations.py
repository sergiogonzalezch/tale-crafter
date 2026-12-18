import pytest
from django.apps import apps
from django.core.management import call_command
from django.db import connection

APPS = ["common", "users", "projects", "documents", "entities", "jobs", "media", "dossiers"]


def existing_tables() -> set[str]:
    with connection.cursor() as cursor:
        return set(connection.introspection.table_names(cursor, include_views=True))


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("app", APPS)
def test_migrations_can_be_reverted_and_reapplied(app):
    own_tables = {model._meta.db_table for model in apps.get_app_config(app).get_models()}
    before = existing_tables()
    assert own_tables <= before
    assert {"v_image_records", "v_entity_contents"} <= before
    try:
        call_command("migrate", app, "zero", verbosity=0)
        assert not own_tables & existing_tables()
    finally:
        call_command("migrate", verbosity=0)
    assert existing_tables() == before


@pytest.mark.django_db
def test_models_have_no_pending_migrations():
    call_command("makemigrations", check=True, dry_run=True, verbosity=0)
