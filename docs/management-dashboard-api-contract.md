# OT UNION management portal: dashboard API contract

**Status:** implementation contract / integration guide. This document does not claim that every endpoint below is already implemented.

## 1. Authentication boundary

The portal must call the API through an authenticated server-side session or a backend-for-frontend (BFF). Do not place access tokens in browser local storage, embed client secrets in frontend code, or expose private document object-storage URLs.

The API's existing security layer validates bearer JWTs against the configured OIDC issuer, audience, and JWKS URL. It expects:
- `iss`, `aud`, `exp`, `iat`, and `sub` claims;
- `tenant_id` as a UUID string;
- `scope` as a space-delimited string.

The identity provider must be configured to issue these claims before protected API calls can work. The frontend must not manufacture or infer a tenant ID or scopes.

## 2. Current API capabilities verified in source

The following routes are present in the current `main` source:
- `GET /api/v1/documents` — list documents; supports `limit`, `offset`, `q`, `direction`, `category_code`, and `status`; requires `documents:read`.
- `GET /api/v1/documents/dashboard/summary` — document dashboard summary; requires `documents:read`.
- `GET /api/v1/documents/dashboard/due-items` — document items requiring attention; requires `documents:read`.
- `POST /api/v1/documents` — create a document; requires `documents:write`.
- Document version, PDF ingestion, assignment, status, and audit operations are implemented under the documents router; each operation enforces its own scope and tenant boundary.

The portal should use the summary and due-items routes for the document portion of the dashboard. It must not substitute hard-coded demo figures when the API is unavailable.

## 3. Dashboard response model

The frontend should treat each dashboard section independently:
- **Document summary:** render only fields returned by the summary endpoint. Keep numeric values in their original units.
- **Due items:** render returned items with their due date and status. Do not invent urgency or completion state.
- **Other modules:** meetings, collective agreement monitoring, finance, reports, and organizational activity must show an explicit “not connected / data unavailable” state until their APIs are implemented and authorized.

For every request, distinguish:
- `401`: session/token missing or expired; prompt for sign-in again.
- `403`: signed-in identity lacks the required scope; show an access-denied state.
- `503`: identity provider or protected service is not configured/available; show a service-not-ready state.
- network/5xx: show a retryable error; never silently fall back to fabricated production data.

## 4. Authorization and tenant isolation

- The API derives tenant context from the validated principal, not from a query parameter or browser state.
- Every database query and object-storage lookup must be tenant-scoped.
- UI visibility is convenience only; backend scope checks are the security boundary.
- Role names and role-to-scope mappings are not approved yet. Proposed role labels (chair, secretary, circle representative, finance officer, auditor, system administrator) must not be treated as actual grants until the union formally approves a permissions matrix.
- Apply least privilege. Finance, personnel, legal, and confidential documents require explicit scopes and audit events.

## 5. Recommended integration sequence

1. Configure the chosen OIDC provider and confirm its issuer, client ID, redirect URI, audience, JWKS URL, and exact token claim mapping.
2. Complete and merge the authenticated identity endpoint after review.
3. Implement a BFF/session flow using Authorization Code + PKCE (or a provider-supported server-side confidential-client flow); protect cookies with Secure, HttpOnly, and SameSite settings.
4. Connect the document dashboard to the two existing document dashboard endpoints.
5. Add role/scope-aware navigation only after the union approves the permissions matrix and the provider issues matching scopes.
6. Implement remaining module APIs before showing live figures for those modules.
7. Test tenant isolation, denied access, expired sessions, audit logging, and backup/restore before production release.

## 6. Production blockers

Production authentication and live dashboard integration are blocked until the identity provider is selected/configured and its token claims are verified. This contract is not a deployment, does not configure DNS or hosting, and does not authorize entry of real member or confidential data into the demo portal.
