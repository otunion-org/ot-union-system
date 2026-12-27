# Browser token and session security audit — 2026-12-27

## Scope

Read-only audit of the browser authentication paths in the proposed unified API configuration work (PR #74), the current FastAPI authentication router, and the browser modules that still accept manually pasted access tokens.

This document does not change production configuration, secrets, identity-provider selection, database state, DNS, deployment settings, or merge status.

## Findings

### 1. The backend currently validates bearer tokens, not browser sessions

- `backend/app/routers/auth.py` exposes `GET /auth/me` and derives identity from `get_current_principal`.
- The existing security dependency validates an OIDC bearer token/JWKS configuration.
- There is no browser Authorization Code callback, server-side session store, cookie issuance/rotation, logout/revocation endpoint, or CSRF mechanism in the current auth router.
- CORS is configured with `allow_credentials=False`; it is not a substitute for a same-origin session/BFF.

### 2. Browser modules still expose manual bearer-token entry

In `web/management-app.js` (and its `frontend/` mirror):

- `renderMembersWorkspace` asks the operator to paste an access token and sends it in an `Authorization: Bearer` header. Its default API field points directly at the Render API origin.
- `renderCollectiveAgreementWorkspace` accepts a token and attaches it to every request, including write operations. The API base is constrained to a relative same-origin path, but the bearer-token workflow remains.
- `renderAiCenter` asks for a bearer token and attaches it to `POST /ai/chat`. The API base is relative-path-only, but this is not a browser session.
- The token is held in the component's JavaScript memory rather than intentionally persisted in localStorage/sessionStorage. This reduces persistence but does not make manual token entry an acceptable long-term authentication design: page scripts and injected script can access it while the page is active.

### 3. The current deployment topology does not yet provide the required BFF

- The static site and API have been observed as separate Render/GitHub deployment resources in prior read-only inspection.
- GitHub Pages does not apply the Vercel rewrite configuration.
- A same-origin browser session cannot be considered operational until the production-serving path actually routes the browser through a BFF and the BFF safely proxies API calls.

## Required implementation sequence

1. Select an identity provider only after an explicit owner decision. No provider is selected by this audit.
2. Implement server-side OIDC Authorization Code flow (with PKCE where applicable), state/nonce validation, secure server-side token storage, and a session cookie using Secure, HttpOnly, and an appropriate SameSite policy.
3. Implement CSRF protection for every state-changing browser request; validate Origin/Referer as an additional defense where appropriate.
4. Implement session expiry, refresh-token rotation, logout and upstream token revocation, plus audit logging and rate limits.
5. Add a same-origin BFF route that proxies only an allowlisted set of API paths and methods. Do not expose arbitrary URL proxying.
6. Migrate the members, collective-agreement, and AI browser modules to cookie-based same-origin requests. Remove manual token inputs and all browser Authorization-header construction only after the BFF/session flow is available.
7. Until the above is complete, keep protected browser actions unavailable rather than presenting manual bearer-token entry as a production login.
8. Add automated tests for unauthenticated requests, expired sessions, cross-tenant access, missing/invalid CSRF tokens, logout, cookie flags, forbidden proxy paths, and authorization-scope enforcement.
9. Validate in an isolated staging environment before any production routing or deployment change.

## Explicit non-changes

- No identity provider was selected or installed.
- No Render service, environment variable, secret, database, migration, DNS record, or production deployment was changed.
- No PR was merged.
- The existing single-site / single-workspace architecture remains the target; this audit does not create another site or homepage.

## Related work

- PR #73: identity-provider decision and BFF planning (draft).
- PR #74: unified same-origin API configuration (draft).
- PR #75: single-origin BFF deployment topology (draft).

## Acceptance criteria

This audit is closed only when the manual-token fields and browser bearer-header paths have been removed after a working BFF session exists, all required session/CSRF tests pass, and staging verification demonstrates the intended single-origin flow. A green static-site build alone is not sufficient evidence of authenticated production readiness.
