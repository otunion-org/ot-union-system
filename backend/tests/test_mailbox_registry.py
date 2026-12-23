import pytest

from app.mailbox_registry import (
    GMAIL_READONLY_SCOPE,
    MailboxSyncState,
    MailboxStatus,
    SyncMode,
    advance_sync_state,
    build_initial_registry,
    message_import_key,
    normalize_mailbox_address,
)


def test_initial_registry_contains_three_agreed_accounts_pending_consent():
    registry = build_initial_registry()
    assert [item.email for item in registry] == [
        "adminotunionorg@gmail.com",
        "onaotueh@gmail.com",
        "bayarjargal.jkh@gmail.com",
    ]
    assert all(item.status == MailboxStatus.PENDING_AUTHORIZATION for item in registry)


def test_registry_requires_oauth_consent_before_connected():
    assert all(item.status != MailboxStatus.CONNECTED for item in build_initial_registry())


def test_mailbox_address_is_normalized_and_validated():
    assert normalize_mailbox_address("  USER@GMAIL.COM ") == "user@gmail.com"
    with pytest.raises(ValueError):
        normalize_mailbox_address("not-an-email")


def test_import_key_is_mailbox_scoped_and_idempotent():
    key = message_import_key(
        provider=__import__("app.mailbox_registry", fromlist=["MailboxProvider"]).MailboxProvider.GMAIL,
        mailbox_email="USER@gmail.com",
        provider_message_id="abc123",
    )
    assert key == "gmail:user@gmail.com:abc123"


def test_sync_cursor_advances_only_as_explicit_committed_state():
    current = MailboxSyncState("user@gmail.com", SyncMode.HISTORICAL_IMPORT)
    updated = advance_sync_state(
        current, next_cursor="page-token-2", success_at="2026-12-23T12:00:00Z",
        historical_page_complete=True,
    )
    assert updated.provider_cursor == "page-token-2"
    assert updated.history_import_complete is True
    assert updated.last_success_at == "2026-12-23T12:00:00Z"


def test_incremental_sync_does_not_mark_history_complete():
    current = MailboxSyncState("user@gmail.com", SyncMode.INCREMENTAL)
    updated = advance_sync_state(current, next_cursor="history-42", success_at="2026-12-23T12:00:00Z")
    assert updated.history_import_complete is False


def test_gmail_scope_is_readonly():
    assert GMAIL_READONLY_SCOPE.endswith("gmail.readonly")
    assert "modify" not in GMAIL_READONLY_SCOPE
