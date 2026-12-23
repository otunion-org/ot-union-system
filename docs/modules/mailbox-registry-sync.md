# Mailbox registry and synchronization foundation

## Initial OT UNION mailbox registry

The agreed initial mailbox list is:
- `adminotunionorg@gmail.com` — current organizational mailbox
- `onaotueh@gmail.com` — historic mailbox 1
- `bayarjargal.jkh@gmail.com` — historic mailbox 2

All three are registered as **pending authorization**. This code does not claim that any account is connected or that historic messages have been imported.

## Authorization and privacy

- Each mailbox owner must complete Google's OAuth consent flow independently.
- Initial Gmail access is read-only (`gmail.readonly`). Do not request mailbox modification scopes for the first import.
- OAuth access/refresh tokens must be encrypted in a dedicated secret store, never in source code, database plaintext, logs, or chat.
- A mailbox can be paused or revoked independently.
- Personal, medical, payroll and other sensitive correspondence must enter restricted human review. Do not send mailbox contents to an AI provider by default.

## Synchronization contract

- Historical import and incremental synchronization have separate modes and cursors.
- A cursor is advanced only after the corresponding page and its imported records are durably committed.
- Import idempotency key is provider + normalized mailbox + provider message ID.
- Each mailbox has independent status and sync state; one failed mailbox must not block the others.
- This foundation does not fetch messages, download attachments, write to the database, move labels, archive, or delete messages.

## Next implementation gates

1. Add a reviewed database migration for mailbox connections, encrypted token references, sync state and message provenance.
2. Implement Gmail OAuth callback with state/PKCE, verified identity matching and revocation.
3. Implement Gmail read-only historical paging and incremental history sync.
4. Connect attachment streams to quarantine + configured ClamAV + private immutable storage.
5. Link imported email provenance to the document register only after authorized human approval.
