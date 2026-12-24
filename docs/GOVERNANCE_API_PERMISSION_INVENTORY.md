# Governance API permission inventory

**Status:** source-code inventory; not an approval of production access policy.  
**Base branch:** `integration/combined-platform`  
**Review rule:** keep existing scope checks until an approved role-to-permission mapping and migration/seed strategy are available. Do not infer committee roles or grant access from this inventory.

## Inspected endpoints

The entries below were checked against router source on the base branch.

| Router | Method / path | Required JWT scope | Database permission dependency |
|---|---|---|---|
| `governance_meetings.py` | `GET /` | `governance:read` | Not present |
| `governance_meetings.py` | `POST /` | `governance:write` | Not present |
| `governance_meetings.py` | `PATCH /{meeting_id}/status` | `governance:write` | Not present |
| `governance_meetings.py` | `POST /{meeting_id}/decisions` | `governance:decisions:write` | Not present |
| `governance_meetings.py` | `GET /{meeting_id}/decisions` | `governance:read` | Not present |
| `governance_meetings.py` | `PATCH /decisions/{decision_id}/status` | `governance:decisions:write` | Not present |
| `governance_meetings.py` | attendance write endpoint | `governance:write` | Not present |
| `governance_meetings.py` | `GET /{meeting_id}/attendance` | `governance:read` | Not present |
| `governance_tasks.py` | `GET /` | `governance:read` | Not present |
| `governance_tasks.py` | task create endpoint | `governance:tasks:write` | Not present |
| `governance_tasks.py` | `PATCH /{task_id}/progress` | `governance:tasks:write` | Not present |
| `governance_tasks.py` | `GET /summary` | `governance:read` | Not present |
| `governance_tasks.py` | `PATCH /{task_id}/review` | `governance:tasks:review` | Not present |
| `governance_tasks.py` | `GET /{task_id}/history` | `governance:read` | Not present |
| `audit.py` | `GET /` | `audit:read` | Not present |

The attendance write endpoint and task-create endpoint are described by their router decorators and scope dependencies; verify their exact paths/body in the full endpoint definitions before client integration.

## Security interpretation

- These three routers currently use JWT scope dependencies (`require_scope`) at the endpoints inspected.
- The database-backed `require_permission()` resolver exists in the application, but it is not wired into these inspected governance/audit endpoints.
- A JWT scope is not evidence that a tenant administrator or union authority approved the user's effective database role.
- Do not add a blanket `require_permission()` dependency until permission codes, role mapping, authorized grantors, revocation/expiry behavior, and tenant-specific seed data are formally approved. An empty mapping can deny legitimate users; an overly broad mapping can expose sensitive governance records.
- Preserve tenant isolation and resource ownership checks. Permission checks must not replace tenant filters or per-resource authorization.

## Required follow-up before production

1. Approve a role-to-permission matrix through the union's authorized governance process.
2. Define the exact permission catalog for meetings, decisions, attendance, tasks, task review, and audit read access.
3. Define who may grant/revoke mappings, the authority reference required, and how expiry/revocation is enforced.
4. Add tenant-isolation, no-grant, revoked-grant, expired-assignment, and resource-level authorization tests for each endpoint family.
5. Wire database permission dependencies incrementally, only after fixtures/migrations and endpoint tests demonstrate the approved behavior.
6. Run PostgreSQL integration tests and a security review before enabling production access.

## Scope of this document

This is a targeted inventory of the three routers named above, not a complete audit of all API routers. It does not certify authentication, authorization, deployment, or production readiness.
