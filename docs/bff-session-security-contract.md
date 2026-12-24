# OT UNION BFF Session Security Contract

**Status:** Architecture contract; implementation is not enabled.
**Applies to:** OT UNION management portal and same-origin `/api/v1` backend.
**Audience:** Backend, web, infrastructure, and security reviewers.

## 1. Purpose and trust boundary

The browser must not act as an OAuth confidential client and must never receive or persist an API bearer token or refresh token. A Backend-for-Frontend (BFF) is the only browser-facing authentication boundary. The BFF owns the OIDC authorization-code exchange, server-side token custody, session lifecycle, CSRF controls, and authenticated proxying to the FastAPI API.

The browser talks only to same-origin routes. The BFF attaches the API access token server-side when forwarding an allowed request to the API. The API remains responsible for validating issuer, audience, signature, expiry, tenant identity, and scopes; a browser session is not a substitute for API authorization.

## 2. OIDC login requirements

Use OpenID Connect Authorization Code Flow with PKCE (S256), through a vetted server-side OIDC client library.

For every login attempt:
- Generate cryptographically random `state`, `nonce`, and PKCE verifier/challenge.
- Bind the state, nonce, and verifier to a short-lived, single-use server-side login transaction.
- Use exact, pre-registered redirect URIs; reject wildcard or caller-supplied redirect destinations.
- Validate the authorization response state before exchanging the code.
- Exchange the code only from the server, authenticate the confidential client as required by the selected provider, and validate ID-token signature, issuer, audience, expiry, nonce, and authorized-party rules where applicable.
- Obtain API access tokens with the intended audience and least-privilege scopes. Do not assume an ID token is an API access token.
- Reject missing or malformed tenant claims. Map the provider's claim names and formats explicitly to the API contract; do not infer a tenant from email, domain, or user-supplied input.

The identity provider is not yet selected/configured in this repository. No issuer, client ID, secret, redirect URI, or provider-specific claim mapping is defined here. Do not enable login until these are supplied and reviewed.

## 3. Browser session requirements

After successful authentication:
- Create a new opaque, cryptographically random session identifier; rotate it rather than adopting any pre-login identifier.
- Store session state and tokens only in a server-side session store with restricted access and encryption at rest where supported.
- Set the session cookie with `Secure`, `HttpOnly`, and an explicitly chosen `SameSite=Lax` (or stricter where the flow permits) attribute; set `Path=/`, omit `Domain` unless required, and use a `__Host-` cookie name when deployment constraints permit.
- Do not put access tokens, refresh tokens, ID tokens, personal data, or authorization claims in cookie values.
- Enforce configurable idle and absolute session lifetimes. Rotate session identifiers after privilege changes and reauthentication.
- Clear the server-side session and expire the cookie on logout. If the provider supports token revocation or end-session, invoke the documented endpoint server-side without exposing tokens to the browser.
- Fail closed when the session store is unavailable.

The exact idle and absolute lifetime values must be approved as deployment configuration; they are intentionally not hard-coded in this contract.

## 4. CSRF, origin, and request protections

Cookie-authenticated state-changing routes require CSRF protection:
- Use a synchronizer token or a correctly implemented signed double-submit pattern.
- Require the CSRF token in a custom request header for POST, PUT, PATCH, and DELETE.
- Validate the request Origin against an explicit allowlist; use Referer as a secondary check where appropriate.
- Do not enable permissive credentialed CORS. Prefer same-origin hosting and reject untrusted origins.
- Reject state-changing requests with missing or invalid CSRF proof.
- Apply request size limits, content-type checks, rate limits, and safe timeout limits at the BFF boundary.

GET, HEAD, and OPTIONS routes must not mutate state.

## 5. API proxy and authorization

- Expose only explicitly allowlisted same-origin `/api/v1` paths and HTTP methods.
- Never implement a generic arbitrary-URL proxy.
- Strip inbound `Authorization`, hop-by-hop headers, and untrusted identity/tenant headers before forwarding.
- Attach the server-held API bearer token; never accept a browser-supplied bearer token as the session credential.
- Preserve API authorization checks. The backend must validate token signature, issuer, audience, expiry, tenant UUID, and required scope on every protected request.
- Do not allow the browser to select or override `tenant_id`, subject, role, or scopes.
- Return only the minimum identity fields needed by the portal. Do not return tokens, raw claims, or unnecessary personal data.
- Treat 401 as an unauthenticated session, 403 as insufficient permission, and 503 as identity-provider/service configuration unavailable. Never silently substitute demo data.

## 6. Audit, logging, and privacy

Record security-relevant events: login success/failure, logout, session expiry, CSRF rejection, authorization denial, token refresh failure, and administrative privilege changes.

Audit records should include timestamp, event type, outcome, correlation ID, and a stable internal actor reference where lawful and necessary. Do not log passwords, authorization codes, cookies, session IDs, access/refresh/ID tokens, client secrets, full sensitive claims, or document contents. Apply access controls and retention rules to audit data.

## 7. Secret and infrastructure handling

Keep OIDC client secrets, signing/encryption keys, session-store credentials, and service credentials in the hosting platform's secret manager. Never commit them to Git, frontend assets, build logs, or documentation. Separate development, staging, and production credentials. Use TLS end-to-end, secure headers, dependency updates, backups, and monitored session-store availability.

Production must use a shared server-side session store if more than one BFF instance can serve requests. In-memory sessions are acceptable only for isolated local development.

## 8. Required configuration inputs

Before implementation can be enabled, the project owner and infrastructure operator must provide and approve:

| Setting | Required decision |
|---|---|
| OIDC issuer / discovery URL | Exact HTTPS issuer |
| OIDC client ID | Registered confidential client |
| Client authentication | Provider-supported method and secret storage |
| Redirect URI | Exact HTTPS callback on production origin |
| Post-logout redirect URI | Exact registered URI |
| API audience | Must match backend `OIDC_AUDIENCE` |
| API scopes | Least-privilege scopes, including `documents:read` where needed |
| Tenant claim | Exact claim name, type, and UUID format |
| Subject mapping | Stable issuer-scoped subject mapping |
| Session store | Redis or equivalent shared store and encryption/access policy |
| Cookie policy | Name, SameSite, idle timeout, absolute timeout |
| CSRF/origin allowlist | Production portal origin(s) |
| Token refresh/revocation | Provider-supported behavior and failure policy |

Never request or place client secrets in chat, source files, or pull-request comments. Configure secrets directly in the hosting provider's secret manager.

## 9. Acceptance and release gates

Do not expose the management portal as an authenticated production service until all applicable checks pass:

1. OIDC discovery and JWKS validation use the configured issuer over HTTPS.
2. Login rejects invalid state, nonce, PKCE, issuer, audience, signature, expiry, and redirect URI.
3. Session fixation is prevented; cookies have the approved security attributes.
4. Tokens exist only server-side and are absent from browser storage, URLs, HTML, logs, and API responses.
5. CSRF and Origin tests reject forged state-changing requests.
6. Unauthenticated requests receive 401; missing identity-provider configuration fails closed; insufficient scopes receive 403.
7. Tenant-isolation tests prove one tenant cannot read or mutate another tenant's records.
8. Logout invalidates the server-side session and follows the provider's approved revocation/end-session behavior.
9. Session expiry, store outage, token refresh failure, and provider outage have safe, tested behavior.
10. Production secrets, TLS, monitoring, backups, and incident response ownership are confirmed.
11. The portal's preview/demo mode is clearly separated from production and cannot display fabricated values as live union data.

## 10. Current repository integration notes

- The FastAPI API already has a bearer-token validation boundary and expects configured OIDC issuer, audience, and JWKS URL.
- The identity endpoint and browser dashboard adapter are proposed in separate open pull requests; they are not assumed merged or production-ready by this document.
- The browser dashboard adapter expects same-origin credentials supplied by a BFF. This contract defines the security requirements but does not implement the BFF runtime.
- The management portal preview must remain clearly labelled as a preview until authentication, authorization, live API integration, and deployment gates are complete.

## 11. Implementation sequence

1. Select the identity provider and register development/staging/production clients.
2. Confirm issuer, audience, redirect URIs, scopes, and tenant claim mapping against real provider-issued test tokens.
3. Implement the BFF using a maintained OIDC library and server-side session store.
4. Add automated tests for login protocol validation, cookies, CSRF, proxy allowlists, scope enforcement, tenant isolation, logout, and failure modes.
5. Integrate the portal with the same-origin BFF routes.
6. Complete security review and staged deployment before enabling production access.
