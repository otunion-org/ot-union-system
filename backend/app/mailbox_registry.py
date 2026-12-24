"""Mailbox registry and safe sync-state primitives.

This module stores no OAuth tokens and performs no network calls. Provider authorization,
credential storage, database persistence and Gmail API ingestion remain separate gates.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
import re


class MailboxProvider(StrEnum):
    GMAIL = "gmail"


class MailboxStatus(StrEnum):
    PENDING_AUTHORIZATION = "pending_authorization"
    CONNECTED = "connected"
    PAUSED = "paused"
    REVOKED = "revoked"
    ERROR = "error"


class SyncMode(StrEnum):
    HISTORICAL_IMPORT = "historical_import"
    INCREMENTAL = "incremental"


@dataclass(frozen=True)
class MailboxRegistration:
    email: str
    provider: MailboxProvider = MailboxProvider.GMAIL
    status: MailboxStatus = MailboxStatus.PENDING_AUTHORIZATION
    display_label: str = ""


@dataclass(frozen=True)
class MailboxSyncState:
    mailbox_email: str
    mode: SyncMode
    provider_cursor: str | None = None
    history_import_complete: bool = False
    last_success_at: str | None = None


INITIAL_OT_UNION_MAILBOXES = (
    MailboxRegistration("adminotunionorg@gmail.com", display_label="Байгууллагын одоогийн имэйл"),
    MailboxRegistration("onaotueh@gmail.com", display_label="Хуучин имэйл 1"),
    MailboxRegistration("bayarjargal.jkh@gmail.com", display_label="Хуучин имэйл 2"),
)

# Read-only scope. Gmail modification scopes are intentionally excluded.
GMAIL_READONLY_SCOPE = "https://www.googleapis.com/auth/gmail.readonly"


def normalize_mailbox_address(address: str) -> str:
    normalized = address.strip().casefold()
    if len(normalized) > 254 or not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", normalized):
        raise ValueError("A valid mailbox email address is required")
    return normalized


def build_initial_registry() -> tuple[MailboxRegistration, ...]:
    """Return the agreed three Gmail accounts, all awaiting owner OAuth consent."""
    seen: set[str] = set()
    result: list[MailboxRegistration] = []
    for mailbox in INITIAL_OT_UNION_MAILBOXES:
        address = normalize_mailbox_address(mailbox.email)
        if address in seen:
            continue
        seen.add(address)
        result.append(MailboxRegistration(
            email=address,
            provider=mailbox.provider,
            status=MailboxStatus.PENDING_AUTHORIZATION,
            display_label=mailbox.display_label,
        ))
    return tuple(result)


def message_import_key(provider: MailboxProvider, mailbox_email: str, provider_message_id: str) -> str:
    """Stable idempotency key; message IDs are scoped to provider + mailbox."""
    mailbox = normalize_mailbox_address(mailbox_email)
    message_id = provider_message_id.strip()
    if not message_id or len(message_id) > 512:
        raise ValueError("A valid provider message ID is required")
    return f"{provider.value}:{mailbox}:{message_id}"


def advance_sync_state(
    current: MailboxSyncState,
    *,
    next_cursor: str | None,
    success_at: str,
    historical_page_complete: bool = False,
) -> MailboxSyncState:
    """Advance a cursor only after the caller has durably committed the page."""
    if not success_at.strip():
        raise ValueError("A successful sync timestamp is required")
    if next_cursor is not None and not next_cursor.strip():
        raise ValueError("Cursor must be non-empty or None")
    return MailboxSyncState(
        mailbox_email=normalize_mailbox_address(current.mailbox_email),
        mode=current.mode,
        provider_cursor=next_cursor,
        history_import_complete=(
            current.history_import_complete or
            (current.mode == SyncMode.HISTORICAL_IMPORT and historical_page_complete)
        ),
        last_success_at=success_at,
    )
