# Document management module — backend v1

## Implemented API

All routes are under `/api/v1/documents` and require OIDC JWT authentication with the relevant scope.

| Method | Route | Scope | Purpose |
|---|---|---|---|
| POST | `/categories` | `documents:admin` | Create a category |
| GET | `/categories` | `documents:read` | List active categories |
| POST | `/` | `documents:write` | Register a document and allocate its number |
| GET | `/` | `documents:read` | Search/filter documents |
| GET | `/{id}` | `documents:read` | Read document metadata |
| POST | `/{id}/versions` | `documents:write` | Upload a new file version |
| GET | `/{id}/versions` | `documents:read` | List versions |
| GET | `/{id}/versions/{version_id}/download` | `documents:read` | Authorized file download |
| POST | `/{id}/submit` | `documents:write` | Submit for review |
| POST | `/{id}/workflow` | `documents:approve` | Approve/reject/request changes/assign |
| GET | `/{id}/workflow-history` | `documents:read` | Read workflow history |
| POST | `/{id}/access-grants` | `documents:admin` | Grant access to restricted/confidential record |
| POST | `/{id}/archive` | `documents:admin` | Archive a document |
| GET | `/alerts/retention-due` | `documents:admin` | Find records reaching retention date |

## Database

Migration: `0003_document_management`

- `document_categories`: tenant-specific document categories.
- `documents`: register, classification, status, number, creator, retention and archive metadata.
- `document_versions`: immutable version metadata, checksum, storage key and uploader.
- `document_access_grants`: explicit user access for restricted/confidential documents.
- `document_workflow_events`: workflow action history and due dates.

The shared `audit_events` table records document actions without copying document content.

## Numbering

New records receive `OT-YYYY-00001` style numbers, scoped to the tenant and calendar year. A tenant-row lock serializes number allocation on PostgreSQL; the unique database constraint remains the final collision guard.

## File security

- Files are stored under `DOCUMENT_STORAGE_PATH`, default `./private_document_storage`, outside the web application's static/public directory.
- The database stores an opaque storage key, not a public URL.
- Upload is limited to 20 MB and an allowlist of file extensions.
- Storage directories/files are set to owner-only permissions where supported.
- Downloads pass through an authenticated API route and re-check tenant and document access.
- Download responses use `application/octet-stream` attachment handling.
- Never commit real documents, member data, or private storage contents to this public repository.

## Required identity-provider scopes

Configure scope issuance for:
- `documents:read`
- `documents:write`
- `documents:approve`
- `documents:admin`

A restricted/confidential document is visible only to its creator, a user with an explicit access grant, or a document administrator. Internal documents require `documents:read`.

## Remaining production work

This is a first backend increment, not a production security certification. Before real records are used:
1. Provision and integration-test OIDC/MFA and role/scope issuance.
2. Move private file storage to a private object store or encrypted private volume with backups and malware scanning.
3. Add transactional cleanup for failed uploads, file integrity verification, and restore tests.
4. Add reviewer/approver policy by document category and segregation of duties.
5. Add access-grant revocation, metadata edit rules, retention disposition approvals, legal holds and immutable audit enforcement.
6. Add concurrency, authorization, upload abuse, cross-tenant isolation and migration integration tests.
7. Configure scheduled notifications for retention dates and workflow deadlines.
