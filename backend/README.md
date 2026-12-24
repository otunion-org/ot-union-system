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

## Current limitations — not production-ready

- No identity provider is provisioned; MFA is not configured or verified.
- Token validation code is present but has not yet been integration-tested against a real provider.
- Role assignment records are not yet connected to scope issuance or administration.
- Tenant scoping is applied in membership queries, but database row-level security and full security review remain outstanding.
- Audit event creation and a tenant-scoped read endpoint are implemented, but append-only database enforcement, rate limiting, operational monitoring, retention, and backup/restore tests remain outstanding.
- Do not enter real member data or expose this API publicly.


## Document register API foundation

The document register stores tenant-scoped metadata and immutable version entries:
- `GET /api/v1/documents` — requires `documents:read`.
- `POST /api/v1/documents` — requires `documents:write`; creates the first version metadata and an audit event.
- `GET /api/v1/documents/{document_id}/versions` — requires `documents:read`.
- `POST /api/v1/documents/{document_id}/versions` — requires `documents:write`; appends a new version and an audit event.

This stage does not upload or serve files. Storage object keys and checksums are server-managed fields and are not accepted from API clients; never use a public URL. Private object storage, malware scanning, signed short-lived download links, retention, legal hold, and append-only version enforcement must be implemented and reviewed before real documents are uploaded. The API remains unavailable until OIDC is configured and must not be treated as production-ready.

## Quarantine-first PDF file ingestion

A protected PDF upload route is available:
- `POST /api/v1/documents/{document_id}/files` — requires `documents:write`; accepts a PDF multipart file and a required `change_note` field.
- The route checks the filename extension and declared media type, then checks the PDF magic header. These checks supplement but do not replace malware scanning.
- The file is written to the private `quarantine/` namespace first, scanned through the configured ClamAV INSTREAM service, and promoted to the private `clean/` namespace only after a clean scan.
- The database version row and audit event are created only after promotion succeeds. A failed database commit triggers best-effort deletion of the promoted object.
- Malware-positive and scanner-unavailable files are never promoted. They remain quarantined and are not exposed by any download route.
- The API response contains the version number and SHA-256 checksum, never the private storage key.

- `GET /api/v1/documents/{document_id}/versions/{version_id}/download` — requires `documents:read`; verifies tenant/document/version ownership and streams only a `clean/` object with private/no-store and nosniff headers. Every successful download creates an audit event. There is no public object URL.

Configuration:
- `DOCUMENT_STORAGE_BACKEND=s3`
- `DOCUMENT_STORAGE_BUCKET` — dedicated private bucket with Block Public Access enabled and no public bucket/object ACLs.
- `DOCUMENT_STORAGE_REGION` and optional `DOCUMENT_STORAGE_ENDPOINT_URL`
- `DOCUMENT_STORAGE_MAX_BYTES` — upload size ceiling (default 20 MiB).
- `CLAMAV_HOST`, `CLAMAV_PORT` (default 3310), and `CLAMAV_TIMEOUT_SECONDS`.

Use a least-privilege workload identity for object storage. The service needs only the bucket/object operations required for put, get, copy, and delete; do not commit access keys. Filesystem storage remains restricted to development/test. Uploads fail closed if the private storage or malware scanner is not configured.

This is still not production-ready: no download endpoint or signed URL is exposed; quarantine retention/cleanup, malware incident review, object versioning, immutable backups, database row-level security, rate limits, PDF content disarm/reconstruction, and a real ClamAV/S3 deployment test remain required before production documents are accepted.

## Document workflow and responsibility handoff

- `GET /api/v1/documents/{document_id}` — requires `documents:read`; returns only a document in the caller's tenant.
- `PATCH /api/v1/documents/{document_id}/status` — requires `documents:write`; enforces the explicit lifecycle transitions: draft → registered → in_review/assigned → responded → closed → archived. Invalid jumps return HTTP 409.
- `GET /api/v1/documents/{document_id}/assignments` — requires `documents:read`; returns the latest 100 responsibility assignments for that tenant/document.
- `POST /api/v1/documents/{document_id}/assignments` — requires `documents:assign`; records the assigned identity-provider subject, responsible unit, due date, note, assigning actor, and audit event. Assigning a registered or in-review document moves it to assigned.
- `PATCH /api/v1/documents/assignments/{assignment_id}/status` — requires `documents:assign`; supports open → in_progress/completed/cancelled and in_progress → open/completed/cancelled. Completed/cancelled assignments are terminal.

The assignee is stored as an identity-provider subject, not as an unverified email address. The API does not yet issue notifications; delivery integration is a later module.

The document metadata schema also supports a proposed category code (GOV, COR, CBA, MTG, LEG, HSE, FIN, MEM, EVD, MED, TMP), counterparty, document date, received/sent timestamps, responsible unit, due date, and summary. These category codes and default values are technical proposals, not an approved records-management policy; the union's authorized body must approve the final taxonomy, numbering format, confidentiality matrix, and retention schedule before operational use.

- `GET /api/v1/documents/dashboard/summary` — requires `documents:read`; returns tenant-scoped document totals, counts by lifecycle status/category, overdue and next-7-day document due dates, and open/overdue responsibility assignments. Closed/archived documents and completed/cancelled assignments are excluded from overdue workload. The reporting date is UTC.
- `GET /api/v1/documents/dashboard/due-items?days=7&include_overdue=true` — requires `documents:read`; returns a unified, tenant-scoped queue of document and assignment deadlines, including days overdue/remaining, responsible person/unit, and lifecycle state. `days` is limited to 0–90 and `limit` to 1–200. Completed/cancelled assignments and closed/archived documents are excluded.


## Автомат дугаарлалт (саналын формат)

Баримтын дугаарыг API-д document_number өгөөгүй үед сервер автоматаар олгоно:
- Ирсэн албан бичиг: ҮЭХ/ИР-YYYY/0001
- Явуулсан албан бичиг: ҮЭХ/ЯВ-YYYY/0001
- Хурлын тэмдэглэл: ҮЭХ/ХТ-YYYY/0001
- Бусад дотоод баримт: ҮЭХ/ДОТ-YYYY/0001

Тоолуур нь tenant, он, цувралаар тусгаарлагдана. PostgreSQL болон SQLite-ийн атомик upsert + returning ашиглан зэрэг бүртгэл хийх үед дугаар давхардахаас хамгаална. Он нь document_date, эсвэл received_at/sent_at, эсвэл серверийн UTC огноогоор сонгогдоно. Хуучин системтэй нийцүүлэхийн тулд хэрэглэгчийн илгээсэн дугаарыг хэвээр хадгална. Энэ формат нь техникийн санал бөгөөд албан ёсны архив, хэрэг хөтлөлтийн журмаар баталгаажуулсны дараа үйлдвэрлэлийн хэрэглээнд нэвтрүүлнэ.
