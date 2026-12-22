# OT UNION CORE — Database-backed Authorization Test and Cutover Plan

**Status:** Test and release-gate specification.  
**Branch:** `integration/combined-platform`  
**No application code, migration, access grant, or deployment is changed by this document.**

## 1. Verified baseline

The current `backend/app/security.py`:
- validates OIDC JWT signature using configured JWKS;
- checks issuer, audience, required claims and token expiry;
- extracts `sub`, `tenant_id`, and whitespace-separated `scope`;
- returns a `Principal(subject, tenant_id, scopes)`;
- authorizes protected routes through `require_scope`, which checks token scopes only;
- returns 503 when the identity provider is not configured.

The current `backend/tests/test_security.py` covers:
- fail-closed behavior when OIDC is not configured;
- bearer token requirement;
- missing scope rejection;
- required scope acceptance;
- oversized token rejection before JWKS lookup.

The tests do not yet establish database-backed role authorization, active-account lookup, circle-level access, grant expiry/revocation, or approval workflow behavior.

## 2. Test layers

### Layer A — Unit tests
Test pure permission resolution and policy functions without HTTP:
- account identity lookup uses exact issuer + subject + tenant;
- inactive tenant/account denies;
- only active, effective, non-expired and non-revoked assignments are considered;
- unknown or inactive permission denies;
- role-to-permission mapping is required;
- tenant and circle scopes are evaluated explicitly;
- missing or ambiguous authorization data denies.

### Layer B — Database tests
Run against SQLite for fast feedback and PostgreSQL for production-equivalent constraints:
- tenant composite foreign keys;
- same-tenant circle assignment;
- unique grant rules;
- expiry and revocation persistence;
- approval uniqueness and distinct approver constraints;
- migration upgrade from the current schema;
- downgrade only if a safe downgrade is defined;
- transaction rollback on partial grant/approval failure.

### Layer C — API tests
For every protected endpoint, test:
- no token;
- invalid token;
- active identity without a grant;
- correct grant and permission;
- wrong tenant;
- wrong circle;
- expired grant;
- revoked grant;
- inactive account;
- inactive tenant;
- database authorization failure;
- user attempting an action outside their role.

### Layer D — Workflow tests
- requester creates request;
- unauthorized approver cannot decide;
- self-approval denied where prohibited;
- duplicate approval denied;
- rejection requires a reason;
- approval creates an effective grant only after all required approvals;
- revocation records actor, reason and time;
- emergency access expires and triggers retrospective review.

## 3. Security invariants

These are release-blocking:
1. A valid JWT is authentication evidence, not by itself an authorization grant.
2. A permission is effective only through an approved active role assignment.
3. Tenant isolation is checked server-side for every resource.
4. Circle scope is checked against the resource, not only a client-provided circle ID.
5. Revoked or expired access is denied on the next request.
6. Database or policy resolution errors fail closed.
7. A user cannot supply their own trusted actor identity, tenant context, approval status or audit actor in request payloads.
8. Sensitive access and all access mutations are auditable.
9. No endpoint falls back to token scope after database RBAC cutover.
10. No production login is enabled until identity and authorization acceptance criteria pass.

## 4. Migration and rollout gates

| Gate | Required evidence | Release decision |
|---|---|---|
| G0 — Design approval | Role catalogue, permission catalogue, scope policy, approver matrix | Governance approval |
| G1 — Schema | Reviewed migration, constraints, SQLite/PostgreSQL tests | Engineering review |
| G2 — Authorization service | Unit tests and fail-closed behavior | Security review |
| G3 — API coverage | Endpoint inventory mapped to permissions; positive and negative tests | Maintainer review |
| G4 — Identity provider | Issuer, audience, JWKS, account provisioning and recovery process verified | Security approval |
| G5 — Staging | Cross-tenant/circle tests, revocation tests, audit review | Staging sign-off |
| G6 — Production | Backup/rollback plan, incident contact, approved deployment window | Explicit deployment approval |

No gate is automatically passed by this document.

## 5. Route migration method

1. Freeze and verify the complete route-to-scope inventory.
2. Define an explicit mapping from each existing scope to an approved permission code.
3. Add database authorization behind a disabled feature flag in test environments.
4. Test one low-risk read-only endpoint.
5. Compare old and new decisions in staging without granting additional access.
6. Migrate routes in small groups, with a rollback path.
7. Remove token-scope authorization as an independent grant only after all protected routes are migrated and verified.
8. Re-run the full backend and frontend CI suite.
9. Conduct a manual authorization review before any production enablement.

Do not run dual authorization as “allow if either old or new says yes”; that creates an authorization bypass. During comparison, the new policy must not grant access that the old policy denied.

## 6. Observability and incident response

Record:
- authorization decision outcome;
- permission code;
- tenant and resource scope;
- actor account ID;
- policy version;
- denial reason code;
- timestamp and correlation ID.

Avoid logging access tokens, passwords, one-time codes, or full sensitive case content.

Security alerts should include:
- repeated cross-tenant/circle denials;
- attempts to approve own privileged requests;
- revoked account activity;
- unexpected privilege escalation;
- repeated failed emergency access review.

## 7. Completion criteria

Database-backed authorization is not ready until:
- every protected route is in the route inventory;
- every route has an approved permission mapping;
- all critical negative tests pass;
- SQLite and PostgreSQL migration tests pass;
- tenant and circle isolation tests pass;
- role grant/revoke lifecycle is auditable;
- identity provider configuration is verified;
- no token-scope fallback remains after cutover;
- CI is green on the exact commit intended for release;
- a human security reviewer signs off.

## 8. Explicit exclusions

This plan does not enable login, provision accounts, grant permissions, import member information, apply migrations, merge pull requests, or deploy production infrastructure.
