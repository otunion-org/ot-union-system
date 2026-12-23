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

Protected API endpoints validate RS256 JWT access tokens against the configured JWKS endpoint and require matching issuer, audience, expiry, subject, tenant claim, and scopes.

Configure these private environment variables only after selecting and setting up a real identity provider:

- `OIDC_ISSUER`
- `OIDC_AUDIENCE`
- `OIDC_JWKS_URL`

If these settings are missing, protected endpoints fail closed with HTTP 503. No local or hard-coded test identity is accepted.

Expected token claims:
- `sub`: identity-provider subject
- `tenant_id`: tenant UUID
- `scope`: space-separated scopes, including the endpoint-specific read/write scopes

## Membership API

- `GET /api/v1/members` — requires `members:read`; returns at most 200 minimal records for the token tenant.
- `GET /api/v1/members/{member_id}` — requires `members:read`; returns one minimal record only when it belongs to the token tenant.
- `POST /api/v1/members` — requires `members:write`; creates a pending membership record and an audit event.
- `PATCH /api/v1/members/{member_id}/status` — requires `members:write`; changes status and records an audit event.
- `PATCH /api/v1/members/{member_id}/circle` — requires `members:write`; assigns an active same-tenant circle and records an audit event.

## Dispute commission API (DRC)

All endpoints are tenant-scoped and require OIDC scopes. Case narratives, employee names, health data, and evidence contents must remain in an approved secure document store; API fields accept only opaque document references.

- `GET /api/v1/disputes` — requires `disputes:read`; lists up to 200 cases for the token tenant.
- `POST /api/v1/disputes` — requires `disputes:write`; creates a case and audit event.
- `GET /api/v1/disputes/{case_id}` — requires `disputes:read`; retrieves one same-tenant case.
- `PATCH /api/v1/disputes/{case_id}/status` — requires `disputes:write`; enforces the configured workflow transitions and records a status change.
- `POST /api/v1/disputes/{case_id}/hearings` — requires `disputes:hearings:write`; schedules a hearing and records an audit event.
- `GET /api/v1/disputes/{case_id}/hearings` — requires `disputes:read`; lists hearings for that same-tenant case.
- `PATCH /api/v1/disputes/{case_id}/hearings/{hearing_id}` — requires `disputes:hearings:write`; updates hearing status and secure references to minutes/decisions.

Workflow status labels are internal tracking states only. They do not decide legal jurisdiction, statutory deadlines, admissibility, quorum, or the legal effect of a commission decision. The commission's establishing instrument and current Mongolian law must be reviewed before production use.

## Circle and audit APIs

- `GET /api/v1/circles` — requires `circles:read`; lists only the token tenant's circles.
- `POST /api/v1/circles` — requires `circles:write`; creates a circle in the token tenant and records `circle.created`.
- `PATCH /api/v1/circles/{circle_id}` — requires `circles:write`; updates a circle or deactivates it with `is_active: false`; records `circle.updated`.
- `GET /api/v1/audit-events?limit=100` — requires `audit:read`; returns up to 200 newest audit metadata records for the token tenant.

## Current limitations — not production-ready

- No identity provider is provisioned; MFA is not configured or verified.
- Token validation code is present but has not yet been integration-tested against a real provider.
- Role assignment records are not yet connected to scope issuance or administration.
- Tenant scoping is applied in API queries, but database row-level security and full security review remain outstanding.
- Secure document storage, encryption/key management, append-only audit enforcement, rate limiting, operational monitoring, retention, and backup/restore tests remain outstanding.
- Do not enter real member data, real dispute narratives, health information, or evidence documents, and do not expose this API publicly.


## Internal governance meetings and decisions

The committee's internal governance meeting module is separate from the dispute commission and memorandum/settlement meeting processes.

Meeting types:
- `governing_body` — authorized governing body meetings.
- `circle` — one of the union's circles.
- `working_group` — a temporary or standing working group.

Endpoints (all tenant-scoped and OIDC-protected):
- `GET /api/v1/governance/meetings` — requires `governance:read`; optional `meeting_type` filter.
- `POST /api/v1/governance/meetings` — requires `governance:write`; registers a planned meeting and authority/source references.
- `PATCH /api/v1/governance/meetings/{meeting_id}/status` — requires `governance:write`; records meeting status.
- `POST /api/v1/governance/meetings/{meeting_id}/attendance` — requires `governance:write`; records one participant's attendance.
- `GET /api/v1/governance/meetings/{meeting_id}/attendance` — requires `governance:read`; lists attendance records.
- `POST /api/v1/governance/meetings/{meeting_id}/decisions` — requires `governance:decisions:write`; registers a decision only after the meeting is marked held.
- `GET /api/v1/governance/meetings/{meeting_id}/decisions` — requires `governance:read`; lists decisions.
- `PATCH /api/v1/governance/meetings/decisions/{decision_id}/status` — requires `governance:decisions:write`; tracks implementation status.

Each decision records its decision type, authority/source reference, effect scope, responsible person, due date, and secure document reference. The system does not infer a body's legal authority, quorum, voting threshold, or binding effect from the meeting type. Those matters must be checked against the current applicable union charter, valid resolutions, delegated powers, and relevant Mongolian law before enabling formal use. Attendance records are not a quorum calculator.

Do not use the governance meeting module to register employer dispute commission hearings or memorandum implementation meetings; those remain in their separate modules.


### Statutory dispute deadline events

The DRC module tracks two legally distinct events separately:
- `unresolved_to_tripartite_10d` — the ten-working-day period after receipt of the commission record stating the dispute could not be resolved, under Labour Law 154.5–154.6 and Commission Rules 3.16.
- `resolved_record_court_confirmation_5d` — the five-working-day period to request court confirmation of a commission's pre-resolved record, under Labour Law 154.11 and Commission Rules 3.15.

Endpoints:
- `GET /api/v1/disputes/{case_id}/deadlines` — requires `disputes:read`.
- `POST /api/v1/disputes/{case_id}/deadlines` — requires `disputes:deadlines:write`; registers one event type, its receipt timestamp, a due date verified by an authorized reviewer, and the verification reference.
- `PATCH /api/v1/disputes/{case_id}/deadlines/{deadline_id}/filed` — requires `disputes:deadlines:write`; records filing timestamp and secure proof reference.

The two event types have separate records and completion states. Completing one does not close the other. The API intentionally does not calculate statutory due dates from weekends alone: official holidays, transferred working days, the exact receipt evidence, and applicable time-counting rules must be checked by an authorized reviewer. The verified due date and reviewer are mandatory. These are legal rights/periods and must not be treated as merely internal service targets.
