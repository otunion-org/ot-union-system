# Backend development

Requires Python 3.11 or newer.

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Then open `http://127.0.0.1:8000/health` or `http://127.0.0.1:8000/docs`.

## Database setup

The local default is SQLite. From the `backend` directory run:

```bash
alembic upgrade head
```

For PostgreSQL, configure `DATABASE_URL` privately. Never commit credentials.

## OIDC authentication

Protected membership endpoints validate RS256 JWT access tokens against the configured JWKS endpoint and require matching issuer, audience, expiry, subject, tenant claim, and scopes.

Configure these private environment variables only after selecting and setting up a real identity provider:

- `OIDC_ISSUER`
- `OIDC_AUDIENCE`
- `OIDC_JWKS_URL`
- `DOCUMENT_STORAGE_ROOT` — absolute path to a dedicated persistent volume outside the public web root; required for PDF upload/download
- `DOCUMENT_UPLOAD_MAX_BYTES` — maximum upload size in bytes (default 15 MiB)

If these settings are missing, protected endpoints fail closed with HTTP 503. No local or hard-coded test identity is accepted.

Expected token claims:
- `sub`: identity-provider subject
- `tenant_id`: tenant UUID
- `scope`: space-separated scopes, including `members:read` or `members:write`

## Membership API

- `GET /api/v1/members` — requires `members:read`; returns at most 200 minimal records for the token tenant.
- `GET /api/v1/members/{member_id}` — requires `members:read`; returns one minimal record only when it belongs to the token tenant.
- `POST /api/v1/members` — requires `members:write`; creates a pending membership record and an audit event.
- `PATCH /api/v1/members/{member_id}/status` — requires `members:write`; changes status to `pending`, `active`, `suspended`, or `resigned`, and records an audit event.
- `PATCH /api/v1/members/{member_id}/circle` — requires `members:write`; assigns an active same-tenant circle, or clears the assignment with `circle_id: null`, and records an audit event.
- Optional `circle_id` must refer to an active circle in the same tenant.

Only membership number, status, circle, ID, and creation time are exposed. No names, contact details, health information, or payroll data are collected by these starter endpoints.

## Circle and audit APIs

- `GET /api/v1/circles` — requires `circles:read`; lists only the token tenant's circles.
- `POST /api/v1/circles` — requires `circles:write`; creates a circle in the token tenant and records `circle.created`.
- `PATCH /api/v1/circles/{circle_id}` — requires `circles:write`; updates a circle or deactivates it with `is_active: false`; records `circle.updated`.
- `GET /api/v1/audit-events?limit=100` — requires `audit:read`; returns up to 200 newest audit metadata records for the token tenant.
- Member creation records `member.created`; status changes record `member.status_changed`. Audit rows store actor subject, action, target type/id and timestamp; they do not copy member personal data.


## Document register API

- `GET /api/v1/documents?q=&status=&limit=50` — requires `documents:read`; lists at most 200 records scoped to the token tenant, with optional title/number/counterparty search and status filter.
- `GET /api/v1/documents/{document_id}` — requires `documents:read`; returns a record only within the token tenant.
- `POST /api/v1/documents` — requires `documents:write`; creates incoming, outgoing, decision, meeting-minutes, or other document metadata and records `document.created`.
- `PATCH /api/v1/documents/{document_id}/status` — requires `documents:write`; changes the workflow status, records an immutable metadata snapshot, and records `document.status_changed`.
- `GET /api/v1/documents/{document_id}/versions` — requires `documents:read`; lists up to 100 immutable metadata snapshots newest-first.
- `GET /api/v1/documents/{document_id}/attachments` — requires `documents:attachments:read`; lists attachment metadata only.
- `POST /api/v1/documents/{document_id}/attachments` — requires `documents:attachments:write`; accepts PDF only, checks the PDF signature and configured size limit, stores it under a random server-generated key, and records SHA-256.
- `GET /api/v1/documents/{document_id}/attachments/{attachment_id}/download` — requires `documents:attachments:read`; tenant-checks both document and attachment, then streams as an attachment with private/no-store and nosniff headers.
- `GET /api/v1/documents/{document_id}/assignments` — requires `documents:read`; lists assignments within the token tenant.
- `POST /api/v1/documents/{document_id}/assignments` — requires `documents:assign`; assigns the record to an OIDC subject, with optional unit, due date, and note.
- `PATCH /api/v1/documents/assignments/{assignment_id}/status` — requires `documents:assign`; moves an assignment through open, in-progress, completed, or cancelled and records an audit event.
- Add `documents:read`, `documents:write`, `documents:assign`, `documents:attachments:read`, and `documents:attachments:write` to the identity provider's access-token scopes before granting access.

The current document number is a collision-resistant temporary identifier, not an approved sequential official register number. PDF attachments are stored on a private local filesystem volume; this is not cloud object storage and the volume must be persistent, access-restricted, encrypted at rest, backed up, and mounted outside the public web root. Uploads are limited to PDF and 15 MiB by default. SHA-256 is recorded for integrity checks. Metadata snapshots are recorded when a document is created and when its status changes. Antivirus scanning, file-content versioning, notifications, and sequential register counters are not implemented. This API remains unavailable for real documents until a production identity provider, authorization policy, secure persistent storage, malware scanning, backups, monitoring, and security review are completed.

## Current limitations — not production-ready

- No identity provider is provisioned; MFA is not configured or verified.
- Token validation code is present but has not yet been integration-tested against a real provider.
- Role assignment records are not yet connected to scope issuance or administration.
- Tenant scoping is applied in membership queries, but database row-level security and full security review remain outstanding.
- Audit event creation and a tenant-scoped read endpoint are implemented, but append-only database enforcement, rate limiting, operational monitoring, retention, and backup/restore tests remain outstanding.
- Do not enter real member data or expose this API publicly.
