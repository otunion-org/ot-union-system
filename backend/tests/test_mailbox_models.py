from app.database import Base
from app import models  # noqa: F401


def test_mailbox_tables_are_registered_in_metadata():
    assert "mailbox_connections" in Base.metadata.tables
    assert "mailbox_sync_states" in Base.metadata.tables
    assert "imported_mail_messages" in Base.metadata.tables


def test_mailbox_persistence_is_tenant_scoped_and_idempotent():
    mailbox = Base.metadata.tables["mailbox_connections"]
    sync = Base.metadata.tables["mailbox_sync_states"]
    messages = Base.metadata.tables["imported_mail_messages"]
    assert any(c.name == "uq_mailbox_tenant_provider_email" for c in mailbox.constraints)
    assert any(c.name == "fk_mailbox_sync_tenant" for c in sync.constraints)
    assert any(c.name == "uq_mailbox_sync_mode" for c in sync.constraints)
    assert any(c.name == "uq_imported_mail_provider_message" for c in messages.constraints)
    assert any(c.name == "fk_imported_mail_mailbox_tenant" for c in messages.constraints)
    assert any(c.name == "fk_imported_mail_document_tenant" for c in messages.constraints)


def test_mailbox_schema_does_not_store_raw_oauth_tokens_or_message_bodies():
    mailbox = Base.metadata.tables["mailbox_connections"]
    messages = Base.metadata.tables["imported_mail_messages"]
    assert "token_secret_ref" in mailbox.c
    assert "access_token" not in mailbox.c
    assert "refresh_token" not in mailbox.c
    assert "body" not in messages.c
