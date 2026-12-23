# Backend Authorization Enforcement Plan

**Status:** Security design draft. No authentication configuration, database migration, or production change is made by this document.

## 1. Reviewed implementation

At commit `79ea3420f90f0995ee579f0aa5ba084ff6bd0375`, `backend/app/security.py` validates OIDC JWT signature using JWKS, issuer, audience, expiry and required claims, then creates a `Principal(subject, tenant_id, scopes)`. `require_scope()` authorizes by checking whether the requested scope is present in the token's `scope` claim.

The `RoleAssignment` model exists in `models.py`, but the reviewed security dependency does not query it. Therefore, the database role assignments are not yet the source of effective authorization in this implementation. The current API trusts scopes issued in a valid token. This is a design gap to resolve before real-user rollout, not evidence that a live production service is exposed.

## 2. Target authorization model

Authorization must combine:
1. Valid OIDC identity (issuer + subject).
2. Active tenant membership / user account.
3. Active role assignment in that tenant.
4. Permission granted to that role.
5. Resource scope (tenant, and circle or classification where applicable).
6. Action permission (read, create, update, approve, export, administer).

A token scope may be used as a coarse outer boundary, but it must not independently grant access to restricted union records when the corresponding server-side assignment is absent or revoked.

## 3. Proposed tables

### Permission
- `id`, `code` (unique, e.g. `agreement:read`), `description`, `module`, `is_sensitive`.

### RolePermission
- `tenant_id`, `role`, `permission_id`, `granted_at`, `granted_by_user_id`.
- Unique `(tenant_id, role, permission_id)`.

### RoleAssignment extension
Add `assigned_by_user_id`, `assigned_at`, `expires_at`, `revoked_at`, `revoked_by_user_id`, and optional `circle_id` / scope type. Enforce same-tenant user and circle references with composite foreign keys.

### UserAccount extension
Add lifecycle state and, only if required, a controlled mapping from external OIDC identity to an internal tenant user. Never store passwords or access tokens.

Do not add new personal data fields without a defined purpose, lawful basis, retention rule, and access policy.

## 4. Permission catalogue proposal

| Module | Read | Write / action | Restricted |
|---|---|---|---|
| Documents | documents:read | documents:write | documents:restricted_read |
| Members | members:read | members:manage | members:restricted_read |
| Circles | circles:read | circles:manage | — |
| Governance | governance:read | governance:manage | governance:approve |
| Tasks | tasks:read | tasks:manage | tasks:review |
| Disputes | disputes:read | disputes:manage | disputes:evidence_read |
| Agreement | agreement:read | agreement:manage | agreement:clause_verify |
| Compliance | compliance:read | compliance:assess, compliance:review | compliance:approve |
| Evidence | evidence:metadata_read | evidence:link | evidence:restricted_read |
| Audit | audit:read | — | audit:export |

Permission names are proposals and must be approved by the union's authorized governing body. A role must not automatically receive every permission in a module.

## 5. Backend enforcement sequence

1. Validate JWT cryptographically and validate issuer/audience/claims.
2. Resolve `(issuer, subject, tenant_id)` to one active `UserAccount`.
3. Confirm tenant is active.
4. Load active, non-expired, non-revoked `RoleAssignment` records for that user and tenant.
5. Resolve permissions from `RolePermission`.
6. Check requested permission and resource scope in the backend service.
7. For circle-scoped resources, verify the user's assignment covers that circle.
8. For restricted evidence, check classification permission on every read/download/export.
9. Record grant/revoke and sensitive access events in audit log.
10. Fail closed: missing account, missing assignment, missing permission, invalid tenant, or unavailable authorization dependency must deny access.

## 6. Required tests

- Valid token + active account + matching role permission: allowed.
- Valid token but no active UserAccount: denied.
- Token contains a scope but database role lacks permission: denied.
- Role assignment revoked or expired: denied immediately.
- User from tenant A requests tenant B resource: denied and no metadata leaked.
- User assigned to circle A requests circle B restricted record: denied.
- Ordinary document reader requests restricted evidence: denied.
- Permission is removed while a token remains valid: subsequent request denied according to the server-side permission cache policy.
- Audit read/export restricted to authorized roles.
- Invalid/missing tenant claim and malformed UUID: denied.
- Authorization database failure: fail closed, not bypassed.

## 7. Operational and governance controls

- Keep login disabled until the identity provider is configured and the tests above pass.
- Require two-person approval for privileged role grants and revocations, where operationally feasible.
- Review privileged roles quarterly and after leadership/employee changes.
- Revoke access promptly when a role ends.
- Maintain an emergency break-glass process with short duration, reason, and mandatory audit review.
- Never grant company-management identities access to union-only deliberations or member personal data merely because of their employer position.
- Tenant administrators may manage only their own tenant and cannot read other tenants.

## 8. Acceptance criteria

No production readiness claim until account resolution, database-backed role-permission enforcement, circle/classification checks, revocation behavior, audit coverage, and cross-tenant denial are implemented and tested. The current `require_scope()` mechanism alone does not satisfy these criteria.

## 9. Next implementation unit

Implement and test the authorization data model and service in isolation before changing business routers. Then migrate one low-risk module behind the new service, validate negative tests, and migrate remaining modules incrementally. Do not turn on OIDC login until the IdP configuration and complete authorization test suite are approved.


## 10. Implemented foundation — database role permissions

**Branch:** `security/database-rbac-foundation`  
**Status:** Foundational schema and resolver added; not yet wired into business routers.

The branch adds:
- A global `permissions` vocabulary with active/inactive state and sensitivity metadata.
- Tenant-scoped `role_permissions` mappings with a required grant actor and authority reference.
- Alembic revision `0020_database_role_permissions`.
- `has_effective_permission()` and `require_permission()` helpers.

The resolver requires both the existing coarse JWT scope and an active database path through tenant → provisioned account → effective role assignment → explicit tenant role mapping → active permission. Unknown mappings, missing assignments, expired/revoked grants and inactive tenants/accounts deny by default.

**Important limitation:** Existing routers still use `require_scope()`; this increment does not silently change production authorization behavior or grant any roles. Router-by-router migration must follow an approved role/permission matrix, with circle and restricted-record checks added independently. No permission seed data is included.
