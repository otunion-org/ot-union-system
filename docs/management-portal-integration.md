# OT UNION Management Portal — API and access integration

## Status

This document describes the integration contract for the management portal. The current `management.html` page is a static preview only. It is not an authenticated application and must not be used to process real member or confidential union data.

## Existing backend contract

The FastAPI application mounts the document router under the configured API prefix (default `/api/v1`). The document endpoints use scope-protected principals:

- `GET /api/v1/documents` — requires `documents:read`
- `POST /api/v1/documents` — requires `documents:write`
- `GET /api/v1/documents/dashboard/summary` — requires `documents:read`
- `GET /api/v1/documents/dashboard/due-items` — requires `documents:read`

The API's `/health` endpoint is a liveness check only. It does not prove that the database, identity provider, malware scanner, or private file storage are ready.

## Authentication requirements before production

1. Configure an OIDC issuer, audience, and JWKS URL in the backend environment.
2. Use Authorization Code Flow with PKCE in the browser. Do not put client secrets in frontend code.
3. Validate issuer, audience, signature, expiry, and allowed signing algorithm on the API.
4. Use short-lived access tokens; do not persist bearer tokens in localStorage.
5. Enforce server-side scopes and tenant boundaries on every request. Hiding a button in the UI is not authorization.
6. Require MFA for privileged union administrator accounts.
7. Use HTTPS, secure cookie/session handling where applicable, CSRF protection for cookie-authenticated writes, and restrictive CORS allowlists.
8. Record authentication, document read/download, create/update, assignment, and permission changes in the audit trail.
9. Never expose private PDF storage paths or public object URLs.
10. Fail closed when identity configuration is missing or invalid in production.

## Suggested roles and scopes

| Role | Read | Write / approve |
|---|---|---|
| Union chair | Organization-wide records, dashboards | Assign work; approve within delegated authority |
| Union secretary | Records and meetings within assigned scope | Register and update documents; prepare minutes |
| Circle representative | Records explicitly shared with their circle | Submit reports and assigned updates |
| Finance officer | Finance records only | Finance entries and reports |
| Auditor | Read-only audit and approved financial records | No record mutation |
| System administrator | Technical configuration metadata | Identity and platform administration; no automatic right to read confidential content |

These are proposed role mappings. The union must approve the final delegation matrix before production. Enforce least privilege and explicit resource-level access on the server.

## Frontend integration sequence

1. Add an OIDC client using Authorization Code + PKCE after issuer/client registration is supplied.
2. Add a central API client that attaches access tokens in memory and handles 401/403 safely.
3. Replace demo KPI values with `GET /api/v1/documents/dashboard/summary`.
4. Replace demo due-work rows with `GET /api/v1/documents/dashboard/due-items`.
5. Add loading, empty, stale-data, and service-error states; never silently show demo values as live values.
6. Add role-aware navigation, while retaining backend authorization as the security boundary.
7. Add integration tests for unauthorized, cross-tenant, expired-token, and insufficient-scope requests.

## Deployment gates

Do not publish the management portal as a live administrative service until all are true:

- OIDC issuer, audience, JWKS and redirect URLs are configured and tested.
- Production database migrations and backups are verified.
- Tenant isolation and role/scope tests pass.
- Private object storage and ClamAV scanning are configured and fail closed.
- HTTPS, CORS, rate limiting, security headers, and audit retention are reviewed.
- No demo/sample data is presented as live organizational data.
- A designated union owner approves the role matrix and document classification rules.

## Current limitations

- The management portal preview is not connected to the API.
- No OIDC client registration or production identity-provider configuration has been supplied.
- No production deployment is performed by this change.
- Demo content must remain clearly labelled and must not contain actual personal or confidential data.
