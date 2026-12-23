# Quarantine-first document ingestion

**Status:** isolated library implementation; no HTTP upload endpoint or production scanner is enabled.

## Implemented

- Separate quarantine and approved private-storage roots are mandatory.
- Incoming streams are bounded by a configured byte limit by the storage adapter.
- PDF, PNG and JPEG are recognized from file signatures, not client filenames.
- The scanner must return an explicit clean result with a scanner identity.
- Scanner unavailable, infected/error status, unsupported signature, oversized input, or integrity mismatch prevents promotion.
- Approved bytes are re-read and checked against the quarantine SHA-256 and size.
- Quarantine objects are removed after success or failure; partially promoted objects are removed on failure.
- Unit tests cover clean promotion, unavailable scanner, unsupported content, oversize input and storage separation.

## Not enabled

This module is not connected to FastAPI routes, database DocumentVersion records, ACLs or production object storage. The scanner provider is still unconfigured, so the default remains fail-closed. This is not a claim that a real antivirus engine is running.

## Before exposing uploads

1. Deploy an approved malware scanner with timeouts, signature updates, health monitoring and an isolated runtime.
2. Add database transaction coordination and durable quarantine lifecycle/reconciliation for process crashes.
3. Persist scan evidence and version metadata with tenant-scoped foreign keys.
4. Connect authorization only after the committee-approved permission matrix and database-backed RBAC are enforced.
5. Add integration tests for cross-tenant denial, interrupted uploads, scanner timeout, malicious test fixtures, cleanup and concurrent requests.
6. Complete security review, backup/restore and privacy/retention approval.

No role grants, public file URLs, credentials or real member documents are introduced.
