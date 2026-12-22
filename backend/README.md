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

## Database and migrations

The local default is SQLite. Configure PostgreSQL privately for a production-like environment. Never commit credentials. Apply only reviewed migrations before deployment.

## OIDC authentication

Protected endpoints validate RS256 JWT access tokens against the configured JWKS endpoint and require matching issuer, audience, expiry, subject, tenant claim, and scopes.

Configure these private environment variables only after selecting and setting up a real identity provider:

- `OIDC_ISSUER`
- `OIDC_AUDIENCE`
- `OIDC_JWKS_URL`

If these settings are missing, protected endpoints fail closed with HTTP 503. No local or hard-coded test identity is accepted.

## Current API surface

- `GET /api/v1/members` and `GET /api/v1/members/{member_id}` — require `members:read`; tenant-scoped, read-only directory access.
- `GET /api/v1/circles` — requires `circles:read`; lists tenant circles.
- `GET /api/v1/circles/summary` — requires `circles:read`; returns aggregate member counts by circle.
- `POST /api/v1/circles` and `PATCH /api/v1/circles/{circle_id}` — require `circles:write`; manage circle structure only, not member assignment.
- `GET /api/v1/dashboard/summary` — requires `dashboard:read`; returns tenant-scoped aggregate counts.
- `GET /api/v1/audit-events` — requires `audit:read`; returns tenant-scoped audit metadata.
- `GET /api/v1/integrations/ot-union-hub/status` — requires `integrations:read`; returns safe integration readiness metadata only.

## Membership system boundary

The separate OT Union Hub membership application remains the authoritative source for member enrollment, personal profile changes, membership status, and circle assignment. This management API must not create members, edit member profiles, change member status, or assign members to circles.

The local `members` table is a transitional read model. Live synchronization is not enabled because the external API contract and read-only credentials have not yet been supplied and verified. Do not enter production membership data into this system.

## Finance module status

Finance endpoints and ledger storage are not implemented yet. Do not record actual dues, income, expenses, balances, or payroll data in the prototype. The finance design must establish approval roles, supporting-document retention, immutable audit history, period closing, and reconciliation before live records are accepted.

## Production limitations

- No identity provider is provisioned; MFA is not configured or verified.
- Token validation has not been integration-tested against a real identity provider.
- Role assignment records are not yet connected to scope issuance or administration.
- Database row-level security, append-only audit enforcement, rate limiting, monitoring, retention, and backup/restore tests remain outstanding.
- Do not expose this API publicly or use it for real personal or financial data until security and operational reviews are complete.
