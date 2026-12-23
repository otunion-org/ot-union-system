# Document Version and Secure File Storage — Implementation Design

**Status:** design proposal; not implemented.
**Branch:** `integration/combined-platform`

## 1. Current verified baseline

The current `Document` model is a tenant-scoped register record. It has no file key, MIME type, byte size, content hash, or version number. The documents router does not upload or download files. No object-storage provider or storage credentials are configured.

The current authentication dependency validates OIDC token scopes. Database-backed role assignment enforcement is not connected. Therefore file endpoints must not be exposed until authorization is strengthened and tested.

## 2. Required separation

- `Document`: stable register identity and business metadata.
- `DocumentVersion`: one immutable uploaded content version.
- `DocumentFileStorage`: storage adapter boundary; database stores opaque object keys and verified metadata only.
- Future `SignatureRequest` and `SignatureEvidence`: reference a specific immutable `DocumentVersion`, never a mutable latest file.

A new upload creates a new version and never overwrites existing bytes. Later edits create another version.

## 3. Proposed DocumentVersion fields

| Field | Requirement |
|---|---|
| id | UUID primary key |
| tenant_id | required; tenant boundary |
| document_id | required; composite same-tenant foreign key |
| version_number | positive integer, unique per document |
| storage_key | opaque random key; never user-supplied path |
| original_filename | sanitized display name only |
| media_type | server-detected and allowlisted |
| byte_size | actual stored size, bounded by configuration |
| sha256 | lowercase SHA-256 of exact stored bytes |
| uploaded_by_subject | authenticated actor |
| uploaded_at | UTC timestamp |
| status | draft / active / superseded / quarantined |
| created_at | UTC timestamp |

Use database constraints for same-tenant ownership and unique `(tenant_id, document_id, version_number)`. Never put raw file bytes, private keys, access tokens, or signature secrets in audit records.

## 4. Storage adapter contract

- `put(stream, key, expected_size_limit)` returns stored metadata.
- `open(key)` returns a read-only stream.
- `delete(key)` is restricted to failed, unreferenced uploads through controlled cleanup.
- `exists(key)` supports integrity and reconciliation checks.

Development may use a private local directory outside the repository and outside the web root. Production requires private object storage, encryption at rest, TLS, least-privilege service credentials, retention controls, and backup/recovery procedures. No cloud vendor or paid service is selected here.

## 5. Upload safety requirements

1. Authenticate and authorize before accepting file bytes.
2. Resolve the parent document inside the caller tenant.
3. Enforce a configurable maximum while streaming; do not trust Content-Length alone.
4. Allowlist formats based on verified content, not extension alone. PDF is only a candidate pending malware-scanning review.
5. Generate storage keys server-side; never use supplied filenames as filesystem paths.
6. Compute SHA-256 while streaming; compare after read-back where supported.
7. Write to temporary/quarantine storage first; promote only after validation and malware scanning.
8. If the database transaction fails, safely clean up the unreferenced object; never delete a committed object.
9. Never return a public object URL. Downloads must use an authorized stream or an approved short-lived scoped URL.
10. Log actor, tenant, document/version IDs, operation, outcome, and timestamp—not content or secrets.

## 6. Proposed API (not implemented)

- `POST /documents/{document_id}/versions` — upload a new version.
- `GET /documents/{document_id}/versions` — list permitted metadata.
- `GET /documents/{document_id}/versions/{version_id}` — read metadata.
- `GET /documents/{document_id}/versions/{version_id}/content` — authorized download.
- `POST /documents/{document_id}/versions/{version_id}/verify` — verify stored hash.

All routes must enforce tenant isolation and database-backed permissions. Version IDs are not authorization.

## 7. Electronic-signature dependency

A future signature request must bind to exact tenant, document, and version IDs; exact SHA-256 digest and media type; signers and verified authority; signing order; explicit intent/consent evidence; provider transaction and certificate validation evidence; trusted timestamp and verification result where applicable.

Any byte change invalidates the prior digest and requires a new version and signature flow. Never store a signer's private key in OT UNION. A drawn signature image must not be represented as a qualified digital signature.

## 8. Release gates

- [ ] Migration graph and all Alembic heads verified; no guessed revision IDs.
- [ ] Tenant-scoped foreign keys and uniqueness tested on supported databases.
- [ ] Database-backed permission enforcement and access lifecycle implemented.
- [ ] File-size, MIME, malformed-file, path traversal, and malware test coverage.
- [ ] Cross-tenant upload/download denial tests.
- [ ] Hash calculation and read-back integrity tests.
- [ ] Interrupted upload and database rollback cleanup tests.
- [ ] Private storage, encryption, backup, restore, and retention decisions approved.
- [ ] Audit event tamper-resistance and retention reviewed.
- [ ] Legal review of e-signature modes and provider integration completed.

## 9. Current blockers and next implementation sequence

The migration directory has repeated numeric filename prefixes (`0002` and `0003`), but source inspection shows the declared `down_revision` links form one sequential chain: `0001_initial_schema` → `0002_audit_events` → `0002_dispute_commission` → `0003_governance_meetings` → `0004_dispute_deadline_events` → `0003_documents` → `0005_governance_tasks` → `0006_document_reply_link`. Therefore duplicate filename prefixes alone do not prove parallel heads. The actual Alembic graph still needs runtime verification with `alembic history`, `alembic heads`, and `alembic current` against a disposable database before adding a migration. The next revision ID must be unique (for example, a descriptive `0007_document_versions` only after confirming the graph), not selected by guessing from the filename sequence.

Then implement: (1) validate migration graph and clean test database; (2) DocumentVersion model and migration; (3) isolated storage adapter; (4) upload validation and integrity service; (5) authorized download and tenant-isolation tests; (6) database-backed permissions; (7) signature request/participant/evidence APIs and provider adapter.

**No production storage, real member files, identity provider, signing provider, paid service, or private key is configured by this design.**
