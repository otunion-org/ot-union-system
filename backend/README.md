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

Protected endpoints validate RS256 JWT access tokens against the configured JWKS endpoint and require matching issuer, audience, expiry, subject, tenant claim, and scopes.

Configure these private environment variables only after selecting and setting up a real identity provider:

- `OIDC_ISSUER`
- `OIDC_AUDIENCE`
- `OIDC_JWKS_URL`

If these settings are missing, protected endpoints fail closed with HTTP 503. No local or hard-coded test identity is accepted.

Expected token claims:
- `sub`: identity-provider subject
- `tenant_id`: tenant UUID
- `scope`: space-separated scopes, including `members:read`, `members:write`, or `ai:use`

## Membership API

- `GET /api/v1/members` — requires `members:read`; returns at most 200 minimal records for the token tenant.
- `GET /api/v1/members/{member_id}` — requires `members:read`; returns one minimal record only when it belongs to the token tenant.
- `POST /api/v1/members` — requires `members:write`; creates a pending membership record and an audit event.
- `PATCH /api/v1/members/{member_id}/status` — requires `members:write`; changes status to `pending`, `active`, `suspended`, or `resigned`, and records an audit event.
- `PATCH /api/v1/members/{member_id}/circle` — requires `members:write`; assigns an active same-tenant circle, or clears the assignment with `circle_id: null`, and records an audit event.

Only membership number, status, circle, ID, and creation time are exposed. No names, contact details, health information, or payroll data are collected by these starter endpoints.

## Circle and audit APIs

- `GET /api/v1/circles` — requires `circles:read`; lists only the token tenant's circles.
- `POST /api/v1/circles` — requires `circles:write`; creates a circle in the token tenant and records `circle.created`.
- `PATCH /api/v1/circles/{circle_id}` — requires `circles:write`; updates a circle or deactivates it with `is_active: false`; records `circle.updated`.
- `GET /api/v1/audit-events?limit=100` — requires `audit:read`; returns up to 200 newest audit metadata records for the token tenant.

## AI HUB foundation

- `GET /api/v1/ai/agents` — requires `ai:use`; lists the seven configured specialist roles.
- `POST /api/v1/ai/ask` — requires `ai:use`; routes a question to a selected specialist or uses conservative keyword-based routing when `agent_id` is `auto`.
- Supported `agent_id` values: `coordinator`, `mn_law`, `intl_labor`, `system_architect`, `developer`, `management`, `auditor`.
- Configure `AI_API_KEY`, `AI_API_BASE_URL`, and `AI_MODEL` only in the server's private environment. The API key is not stored in this repository.
- Requests must explicitly set `confirm_no_sensitive_data: true`. Do not send real member records, health data, passwords, tokens, or other confidential information to an external AI provider.
- The current AI HUB is an initial single-specialist request flow, not autonomous multi-agent decision-making. Legal, employment, financial, membership, and organizational decisions require authorized human review. Current-law claims must be checked against official sources.

Example request body (send only non-sensitive test content):

```json
{
  "query": "Хамтын гэрээний хэрэгжилтийг үнэлэх шалгуур санал болго",
  "agent_id": "mn_law",
  "language": "mn",
  "confirm_no_sensitive_data": true
}
```

## Current limitations — not production-ready

- No identity provider is provisioned; MFA is not configured or verified.
- Token validation code is present but has not yet been integration-tested against a real provider.
- Role assignment records are not yet connected to scope issuance or administration.
- Tenant scoping is applied in membership queries, but database row-level security and full security review remain outstanding.
- Audit event creation and a tenant-scoped read endpoint are implemented, but append-only database enforcement, rate limiting, operational monitoring, retention, and backup/restore tests remain outstanding.
- The AI HUB requires a privately configured provider key and an identity token with the `ai:use` scope; it has not yet been tested against a live provider in this repository workflow.
- Do not enter real member data or expose this API publicly.
