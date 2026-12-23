# Authorization Schema Migration Design

**Status:** Implementation-ready design proposal; not an applied migration.  
**Reviewed base commit:** `6404b95405c906c1df462031dee7d1f8621ed4b6`

## 1. Existing schema confirmed

The current `backend/app/models.py` contains:
- `Tenant`: organization boundary and active flag.
- `Circle`: tenant-scoped circle with code and active flag.
- `Member`: tenant-scoped membership record and optional circle.
- `UserAccount`: tenant-scoped OIDC `issuer + subject`, optional member link, active flag.
- `RoleAssignment`: tenant-scoped user + free-text role, unique per tenant/user/role.

`RoleAssignment` currently has only `created_at`; no revocation, expiry, assigning actor, or circle scope. The security dependency currently validates OIDC JWT and token scopes but does not resolve `UserAccount` or `RoleAssignment` from the database.

## 2. Minimal safe schema change

Avoid replacing the existing identity tables. Extend them and add a normalized permission catalogue.

### 2.1 permissions
- `id` UUID primary key
- `code` VARCHAR(100), unique, immutable after use
- `description` VARCHAR(300)
- `module` VARCHAR(60)
- `is_sensitive` BOOLEAN
- `created_at`

### 2.2 role_permissions
- `id` UUID primary key
- `tenant_id` UUID not null
- `role` VARCHAR(60) not null
- `permission_id` UUID not null
- `created_at`, `created_by_subject`
- Unique `(tenant_id, role, permission_id)`
- Composite FK `(tenant_id, role)` cannot reference role assignments directly; use a separate tenant role catalogue if role lifecycle and empty roles need to be represented. For the first increment, role string is an approved controlled code enforced by validation.

### 2.3 role_assignments extension
Add:
- `assigned_by_subject` nullable only for a controlled migration/backfill; required for new grants.
- `expires_at` nullable.
- `revoked_at` nullable.
- `revoked_by_subject` nullable.
- `grant_reason` non-empty for new grants.
- `scope_type` with controlled values `tenant` or `circle`.
- `circle_id` nullable.

Constraints:
- Tenant-scoped composite FK `(tenant_id, circle_id)` → `circles(tenant_id, id)`.
- Check: tenant scope requires null circle; circle scope requires non-null circle.
- A revoked assignment is never effective.
- Expired assignments are never effective.
- Keep historical rows; do not hard-delete grants.
- Revisit the current unique constraint `(tenant_id,user_id,role)`: it prevents a user from holding the same role in multiple circles. Replace it with a uniqueness rule that includes scope, e.g. `(tenant_id,user_id,role,scope_type,circle_id)`, using a DB-safe approach for nullable values. SQLite/PostgreSQL behavior must be tested.

### 2.4 UserAccount lifecycle
Keep `is_active` and identity uniqueness. Add an optional `deactivated_at` and `deactivation_reason_code` only if lifecycle reporting requires them. Do not add personal identity fields or credentials.

## 3. Permission resolution service

Create one backend service function with this contract:

`resolve_permissions(db, principal, resource_circle_id=None, resource_classification=None)`

It must:
1. Match the principal's exact `issuer`, `subject`, and `tenant_id` to one active `UserAccount`.
2. Confirm active tenant.
3. Load only non-revoked and non-expired assignments for that user and tenant.
4. Resolve role permissions for the same tenant.
5. Apply tenant/circle scope.
6. Apply resource classification restrictions.
7. Return an immutable permission set or deny.
8. Fail closed on database errors or inconsistent identity mapping.

Do not cache authorization decisions initially. Add caching only after a revocation invalidation design is tested.

## 4. Migration and rollout order

1. Add permission and role-permission tables.
2. Extend role assignments with nullable history fields and scope.
3. Seed a minimal permission catalogue only; do not silently grant all permissions to existing roles.
4. Create an explicit reviewed role-to-permission matrix as a separate seed/configuration artifact.
5. Add service and unit tests without changing protected router behavior.
6. Add account-resolution tests and negative authorization tests.
7. Migrate one low-risk read endpoint behind the service.
8. Review logs and test cross-tenant / circle-scope denial.
9. Migrate remaining endpoints incrementally.
10. Configure OIDC only after all required authorization checks pass.

## 5. Required test matrix

- Existing user account in active tenant + valid assignment + permission: allow.
- Missing/inactive account: deny.
- Inactive tenant: deny.
- Token scope present but DB permission absent: deny.
- Assignment expired/revoked: deny.
- Circle assignment for circle A against circle B: deny.
- Tenant-scoped assignment: access only within the same tenant.
- Duplicate role grants with same scope: reject.
- Same role in two different circles: allowed only if the chosen uniqueness design supports it.
- Cross-tenant circle ID: reject at DB constraint and API layer.
- Permission lookup database failure: deny.
- Grant/revoke actor and reason are audited.
- SQLite and PostgreSQL migration upgrade/downgrade tests pass.

## 6. Decisions requiring governance approval

Before implementation, the union must approve:
- Role catalogue and role names.
- Who can grant/revoke roles.
- Whether circle leaders see only their circle or wider aggregate reports.
- Which record classifications exist.
- Who can read restricted legal evidence and personal/member data.
- Whether privileged grants require two-person approval.
- Retention and periodic access-review rules.

## 7. Safety boundary

This design does not enable login, assign permissions, create users, or grant access. Existing role rows must not be auto-promoted into broad permissions. No production deployment is authorized by this document.
