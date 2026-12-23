# Mailbox persistence schema (migration 0021)

Migration `0021_mailbox_registry` follows `0020_database_role_permissions`.

## Tables
- `mailbox_connections`: tenant-scoped Gmail account, verified owner/authorization metadata, lifecycle status and an opaque external `token_secret_ref`. Raw OAuth tokens are not stored.
- `mailbox_sync_states`: independent historical-import and incremental cursors per mailbox.
- `imported_mail_messages`: provider message/thread identifiers, received timestamp, optional content hash, review state and optional link to a tenant-scoped document record.

## Safety properties
- Unique mailbox address per tenant/provider.
- Unique sync state per mailbox and sync mode.
- Provider message ID is idempotent within a mailbox.
- Composite foreign keys prevent cross-tenant mailbox/document links.
- Imported messages default to `pending_review`; no automatic official registration.
- Message bodies and OAuth tokens are intentionally excluded from these tables.
- `token_secret_ref` is an opaque reference only; deployment must provide a managed encrypted secret store before OAuth can be enabled.

## Not implemented by this migration
No mailbox records are seeded, no OAuth callback or token exchange exists, and no Gmail data is fetched. Existing three addresses remain proposed registrations in the provider-neutral code until an authorized tenant setup process inserts them.
