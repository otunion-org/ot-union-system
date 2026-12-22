# OT UNION CORE — Access Control API and Database Implementation Blueprint

**Status:** Technical implementation blueprint; not an applied code change.  
**Reviewed branch:** `integration/combined-platform`  
**Reviewed files:** `backend/app/models.py`, `backend/app/security.py`, `backend/app/schemas.py`, `backend/app/database.py`

## 1. Current technical baseline

- SQLAlchemy declarative models and request-scoped database sessions are in use.
- `Principal` currently contains `subject`, `tenant_id`, and token `scopes`.
- `get_current_principal` validates OIDC JWT claims and fails closed when OIDC configuration is absent.
- `require_scope` currently checks token scopes.
- `UserAccount` is keyed by tenant + OIDC issuer + subject.
- `RoleAssignment` is currently a minimal tenant/user/role record.
- Existing protected routes depend on `require_scope`; no route should be switched until database-backed resolution is tested.

## 2. Proposed database entities

### 2.1 Permission
`permissions`
- `id` UUID primary key
- `code` unique, non-empty, immutable once referenced
- `description`, `module`, `classification`
- `is_active`, `created_at`

Permissions are global definitions, not grants. A permission definition alone gives no user access.

### 2.2 RolePermission
`role_permissions`
- `id` UUID primary key
- `tenant_id`
- `role_code`
- `permission_id`
- `created_at`, `created_by_subject`
- unique `(tenant_id, role_code, permission_id)`
- composite tenant FK to permissions only if permission definitions are tenant-scoped; otherwise use ordinary permission FK plus tenant ownership validation in service.

### 2.3 RoleAssignment
Extend existing `role_assignments` with:
- `scope_type`: `tenant` or `circle`
- `circle_id` nullable
- `status`: `active`, `revoked`, `expired`
- `assigned_by_subject`
- `grant_reason`
- `effective_at`, `expires_at`
- `revoked_at`, `revoked_by_subject`, `revocation_reason`
- `decision_reference`
- `created_at`, `updated_at`

Constraints:
- Circle scope requires a circle ID; tenant scope forbids it.
- `(tenant_id, circle_id)` must reference a circle in the same tenant.
- New grants require actor, reason and decision reference for privileged roles.
- Revocation is soft/historical; never delete access history.
- Unique active grant semantics must work in SQLite and PostgreSQL. Do not rely on nullable composite uniqueness without tests. A dedicated normalized scope key or partial unique index can be considered after checking both supported DBs.

### 2.4 AccessRequest
`access_requests`
- `id`, `tenant_id`
- `requester_user_id`, `target_user_id`
- `role_code`, `scope_type`, `circle_id`
- `justification`
- `requested_effective_at`, `requested_expires_at`
- `status`: `pending`, `approved`, `rejected`, `cancelled`
- `decision_reference`, `created_at`, `decided_at`

### 2.5 AccessApproval
`access_approvals`
- `id`, `tenant_id`, `access_request_id`
- `approver_user_id`, `decision`, `reason`, `decided_at`
- unique request + approver
- self-approval blocked for privileged roles
- distinct approvers required where policy specifies dual approval

### 2.6 AuditEvent
Use the existing append-only audit pattern. Add event names for access lifecycle; do not store tokens, secrets, or unnecessary personal data.

## 3. API contract proposal

All routes are tenant-scoped and require authenticated active user plus the named permission.

| Method | Route | Permission | Purpose |
|---|---|---|---|
| POST | `/api/v1/access/requests` | `access:request:create` | Request a role |
| GET | `/api/v1/access/requests` | `access:request:read` | List requests within authorized scope |
| GET | `/api/v1/access/requests/{id}` | `access:request:read` | View request and decisions |
| POST | `/api/v1/access/requests/{id}/approve` | `access:request:approve` | Approve, subject to separation of duties |
| POST | `/api/v1/access/requests/{id}/reject` | `access:request:approve` | Reject with reason |
| POST | `/api/v1/access/requests/{id}/cancel` | `access:request:cancel` | Requester cancels pending request |
| GET | `/api/v1/access/assignments` | `access:assignment:read` | List active/historical grants |
| POST | `/api/v1/access/assignments/{id}/revoke` | `access:roles:revoke` | Revoke a grant |
| GET | `/api/v1/access/roles` | `access:roles:read` | List approved role catalogue |
| GET | `/api/v1/access/me` | authenticated | Return caller's effective permissions |

The `/me` endpoint must return only the caller's own role and permission summary, not internal policy or other users' assignments.

## 4. Request and response validation

- UUIDs validated by Pydantic.
- Role code must exist in the approved role catalogue.
- Circle ID must belong to the principal's tenant and be active.
- Effective date must not be after expiry date.
- Justification and decision reference required for privileged grants.
- Requester cannot approve own privileged request.
- Repeated approval by same approver rejected.
- Revoked/expired grant cannot be reactivated; create a new grant or new request.
- Client cannot submit `tenant_id`, actor subject, approval state or audit actor as trusted values. Derive actor and tenant from authenticated principal.

## 5. Authorization service contract

Suggested service functions:
- `resolve_active_account(db, principal)`
- `get_effective_permissions(db, user_account, at_time)`
- `has_permission(db, principal, permission_code, resource_circle_id=None, resource_case_id=None)`
- `require_permission(permission_code)`

Decision algorithm:
1. Resolve active tenant and exact active UserAccount.
2. Load active role grants within the same tenant.
3. Check effective and expiry times, revocation status.
4. Resolve approved role-permission links.
5. Match tenant or circle scope to the target resource.
6. Apply case assignment and classification checks where relevant.
7. Return allow only on complete positive match; otherwise deny.
8. Fail closed on database errors or ambiguous identity.

Do not initially cache effective permissions. Revocation must take effect on the next request. If caching is later introduced, it requires reliable invalidation and tests.

## 6. Backward-compatible migration strategy

1. Add new tables without changing existing authorization behavior.
2. Extend RoleAssignment with nullable columns and safe defaults only where semantically correct.
3. Backfill existing assignments as `legacy_unreviewed` or leave them non-effective until approved; never silently grant permissions.
4. Add the approved role and permission seed data only after governance approval.
5. Add service unit tests and API tests.
6. Add a feature flag defaulting database RBAC to disabled in non-production test environments only; production remains unchanged.
7. Migrate one low-risk read route in a test branch.
8. Validate cross-tenant, cross-circle, revoked, expired and no-role denials.
9. Migrate other routes incrementally.
10. Enable OIDC only after all authorization acceptance criteria pass and deployment is separately approved.

## 7. Critical tests

- Active account + active tenant + matching grant + permission → allow.
- Valid JWT scope but no DB grant → deny after RBAC cutover.
- Inactive account or tenant → deny.
- Expired/revoked assignment → deny.
- Circle A assignment accessing circle B resource → deny.
- Circle ID from another tenant → reject.
- No mapping for a role → deny.
- Permission inactive → deny.
- Access request self-approval for privileged role → deny.
- Two approvals from same user → reject.
- Database unavailable → deny, no fallback to token scope.
- Revoke grant, then immediately repeat request → deny.
- SQLite migration upgrade/downgrade and PostgreSQL migration tests pass.

## 8. Open decisions

Before writing migrations, confirm:
- Whether role catalogue is global or tenant-defined.
- Exact role codes and approving body.
- Circle-level visibility policy for each resource.
- Whether case assignments are represented by a new table or existing dispute ownership.
- Whether dual approval is required for all privileged roles or selected operations.
- Supported production database engine and migration constraints.

## 9. Non-goals

This blueprint does not:
- configure an identity provider;
- create user accounts;
- grant permissions;
- import actual member records;
- enable login;
- deploy production services;
- merge any pull request.

Implementation begins only after governance decisions and a reviewed migration plan.
