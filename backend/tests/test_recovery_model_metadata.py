"""Static metadata contract tests for recovery-branch ORM additions.

These tests deliberately use an isolated in-memory SQLite database. They do not
claim PostgreSQL/Alembic migration parity or validate production connectivity.
"""
from sqlalchemy import create_engine, inspect

from app.database import Base
from app import models  # noqa: F401 - registers all mapped tables


def test_recovery_orm_registers_document_and_mailbox_tables():
    expected = {
        "document_categories",
        "document_number_sequences",
        "mailbox_connections",
        "mailbox_sync_states",
        "imported_mail_messages",
        "mailbox_oauth_states",
    }
    assert expected.issubset(set(Base.metadata.tables))


def test_document_category_and_sequence_metadata_contract():
    category = Base.metadata.tables["document_categories"]
    sequence = Base.metadata.tables["document_number_sequences"]

    assert {
        "id", "tenant_id", "code", "name_mn", "description",
        "default_confidentiality", "vocabulary_version", "is_active",
        "approved_at", "approved_by_subject", "created_at",
    } == set(category.columns.keys())
    assert {
        "id", "tenant_id", "year", "direction", "category_code",
        "next_value", "updated_at",
    } == set(sequence.columns.keys())

    category_constraints = {c.name for c in category.constraints}
    sequence_constraints = {c.name for c in sequence.constraints}
    assert "uq_document_category_tenant_code" in category_constraints
    assert "ck_document_category_known_code" in category_constraints
    assert "uq_document_number_sequence_bucket" in sequence_constraints
    assert "ck_document_number_sequence_direction" in sequence_constraints


def test_mailbox_metadata_has_tenant_boundaries_and_unique_provider_ids():
    connection = Base.metadata.tables["mailbox_connections"]
    sync = Base.metadata.tables["mailbox_sync_states"]
    imported = Base.metadata.tables["imported_mail_messages"]
    oauth = Base.metadata.tables["mailbox_oauth_states"]

    assert "uq_mailbox_tenant_provider_email" in {
        c.name for c in connection.constraints
    }
    assert "fk_mailbox_sync_tenant" in {c.name for c in sync.constraints}
    assert "uq_imported_mail_provider_message" in {
        c.name for c in imported.constraints
    }
    assert "fk_imported_mail_mailbox_tenant" in {
        c.name for c in imported.constraints
    }
    assert "uq_mailbox_oauth_state_hash" in {c.name for c in oauth.constraints}
    assert "fk_mailbox_oauth_state_mailbox_tenant" in {
        c.name for c in oauth.constraints
    }


def test_all_registered_orm_tables_create_in_isolated_sqlite():
    engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(engine)
    inspector = inspect(engine)
    created = set(inspector.get_table_names())
    assert set(Base.metadata.tables).issubset(created)
    engine.dispose()
