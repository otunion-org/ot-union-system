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

The local default is SQLite. From the `backend` directory run `alembic upgrade head`. For PostgreSQL, configure `DATABASE_URL` privately. Never commit credentials.

## OIDC authentication and account provisioning

Protected API endpoints validate RS256 JWT access tokens against the configured JWKS endpoint and require matching issuer, audience, expiry, issued-at time, subject, tenant UUID, and endpoint-specific scopes. The API then checks that the tenant is active and that an active `user_accounts` record exists for the exact issuer, subject, and tenant. A valid identity-provider token alone does not grant access to an unprovisioned or disabled account.

Configure these private environment variables only after selecting and setting up a real identity provider:
- `OIDC_ISSUER`
- `OIDC_AUDIENCE`
- `OIDC_JWKS_URL`

If these settings are missing, protected endpoints fail closed with HTTP 503. No local or hard-coded test identity is accepted.

Expected token claims:
- `sub`: identity-provider subject
- `tenant_id`: tenant UUID
- `scope`: space-separated scopes, including endpoint-specific read/write scopes

### Current identity endpoint

- `GET /api/v1/auth/me` — requires a valid bearer token and an active provisioned account; returns subject, tenant UUID, and granted scopes. It never returns the raw token.

## Membership API

- `GET /api/v1/members` — requires `members:read`; returns at most 200 minimal records for the token tenant.
- `GET /api/v1/members/{member_id}` — requires `members:read`; returns one minimal record only when it belongs to the token tenant.
- `POST /api/v1/members` — requires `members:write`; creates a pending membership record and an audit event.
- `PATCH /api/v1/members/{member_id}/status` — requires `members:write`; changes status and records an audit event.
- `PATCH /api/v1/members/{member_id}/circle` — requires `members:write`; assigns an active same-tenant circle and records an audit event.

## Current limitations — not production-ready

- No identity provider is provisioned; real login and MFA are not configured or verified.
- No user-account provisioning/admin API exists yet; account records require a controlled administrative provisioning process.
- Role assignment records are not yet connected to scope issuance or administration; scopes currently come from the trusted identity-provider token.
- Tenant scoping is applied in API queries, but database row-level security and full security review remain outstanding.
- Secure document storage, encryption/key management, append-only audit enforcement, rate limiting, operational monitoring, retention, and backup/restore tests remain outstanding.
- Do not enter real member data, real dispute narratives, health information, or evidence documents, and do not expose this API publicly.


## Health and safety incident API

- `POST /api/v1/safety-incidents` — requires `safety:report`; records a minimal incident report and a content-free audit event.
- `GET /api/v1/safety-incidents` — requires `safety:read`; returns standard-confidentiality records only. Restricted records require the additional `safety:read_restricted` scope.
- `PATCH /api/v1/safety-incidents/{incident_id}/status` — requires `safety:manage`; enforces explicit workflow transitions and records an audit event.
- Evidence is represented only by a secure storage reference; evidence bytes and sensitive attachments must live in a separately authorized storage service.
- This API does not replace emergency reporting, statutory accident investigation, or the employer's approved HSE process. Do not send real incident narratives or personal/medical information until identity, restricted-scope governance, secure storage, retention, monitoring, and incident-response controls have passed production review.
