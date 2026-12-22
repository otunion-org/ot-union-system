# OT UNION CORE — User Access Lifecycle and Approval Workflow

**Status:** Governance and implementation design draft.  
**Reviewed source:** `backend/app/models.py` on branch `integration/combined-platform`.  
**No database migration or access change is made by this document.**

## 1. Current baseline

The current schema contains:
- `Tenant` with `is_active`.
- `Circle` with `tenant_id` and `is_active`.
- `UserAccount` with tenant, OIDC issuer/subject, optional member link and `is_active`.
- `RoleAssignment` with tenant, user, role and created timestamp.

The current `RoleAssignment` does not record the grantor, reason, expiry, revocation, or circle scope. The authentication dependency validates the OIDC token and checks token scopes; it does not yet use these database role assignments as the effective permission source.

## 2. Lifecycle states

### User account
`INVITED → ACTIVE → SUSPENDED → DEACTIVATED`

- INVITED: identity is expected but no access is granted.
- ACTIVE: identity provider verified and account approved.
- SUSPENDED: temporary hold; all protected access denied.
- DEACTIVATED: access permanently disabled; retain required audit history.

Do not equate membership status with login status. A member can be a member without having a system account, and an account can be disabled without deleting the underlying membership record.

### Role assignment
`REQUESTED → APPROVED → ACTIVE → EXPIRED / REVOKED`

Only ACTIVE, non-expired, non-revoked grants are effective. Missing or ambiguous state means DENY.

## 3. Access request record

Proposed entity: `AccessRequest`

Required fields:
- `id`, `tenant_id`
- `requester_user_id`
- `target_user_id` (or invited identity reference)
- `requested_role_code`
- `scope_type` (`tenant` or `circle`)
- `circle_id` (required only for circle scope)
- `business_justification`
- `requested_start_at`, `requested_end_at`
- `status`
- `created_at`, `decided_at`
- `decision_reference` (governing meeting/minutes/decision identifier)

No password, access token, refresh token, or one-time code is stored.

## 4. Approval policy

Proposed minimum controls for governing-body approval:

1. Requester cannot approve their own privileged access request.
2. Role grant approver must hold a separate approved `access:roles:grant` permission.
3. High-privilege roles require two distinct approvers or a recorded governing-body decision.
4. Circle-scoped access requires confirmation from the authority designated for that circle, plus central access administration if policy requires.
5. Access to restricted legal cases requires case assignment or a separate case-specific approval.
6. Finance write and finance approve permissions must be held by different people for the same transaction.
7. Approval must specify scope, reason, effective date, expiry/review date and decision reference.
8. Emergency access must be time-limited, explicitly justified, audited, and reviewed after use.

These are proposals, not a statement of the union's currently adopted rules.

## 5. Joiner workflow

1. An authorized administrator creates an invitation referencing an approved OIDC identity process.
2. User authenticates through the configured identity provider.
3. Backend resolves exact `issuer + subject + tenant_id` to an active `UserAccount`.
4. The governing authority's decision / appointment record is checked.
5. A separate access request is approved.
6. Role assignment is created with grantor, reason, scope, effective period and decision reference.
7. Audit event records request, approval and activation.
8. User receives only the minimum permissions required for the assigned function.

Do not create an account from an unverified email address alone.

## 6. Mover workflow

When a person changes role or circle:
1. Create a new access request for the new role/scope.
2. Confirm the new appointment or circle assignment.
3. Revoke or expire the old grant as part of the same controlled change.
4. Re-evaluate access to restricted records and case assignments.
5. Preserve audit history.
6. Verify that the old circle's identifiable member records are no longer accessible.

Do not simply add the new role and leave the old role active indefinitely.

## 7. Leaver / suspension workflow

Trigger events may include end of elected term, end of appointment, resignation from a role, employment/member status change where relevant, security incident, or governing-body decision.

1. Verify the authorized trigger and decision reference.
2. Suspend or revoke affected access promptly.
3. Revoke active sessions at the identity provider where supported.
4. Remove privileged role grants, including circle and case-specific grants.
5. Preserve records and audit events under the retention policy.
6. Reassign open tasks, document ownership and case responsibilities through a recorded decision.
7. Confirm access removal with a negative test.

Membership record deletion is not the default response to account deactivation.

## 8. Periodic access review

Recommended review cadence for governance approval:
- Privileged roles: monthly.
- Restricted legal and finance access: quarterly or after each case/transaction close.
- Ordinary operational roles: every six months.
- All role assignments: on appointment/term change and at annual governance review.

Review outcomes: CONFIRMED, MODIFY, REVOKE, or INVESTIGATE. Store reviewer, timestamp, rationale and decision reference.

## 9. Audit event catalogue

At minimum, append-only audit events:
- `access.requested`
- `access.approved`
- `access.rejected`
- `access.activated`
- `access.suspended`
- `access.revoked`
- `access.expired`
- `access.reviewed`
- `access.emergency_granted`
- `access.emergency_reviewed`

Each event should record tenant, actor, target account, role, scope, timestamp, reason code and decision reference. Do not log tokens, passwords, one-time codes, or unnecessary personal data.

## 10. Authorization decision order

For every protected request:
1. Validate token signature, issuer, audience, expiry and required claims.
2. Resolve active tenant.
3. Resolve exact active account by issuer, subject and tenant.
4. Load active role grants.
5. Resolve permissions from approved role-permission mappings.
6. Check tenant scope.
7. Check circle scope against the target resource.
8. Check case-specific assignment / restricted classification where applicable.
9. Deny by default if any check fails or required data is unavailable.
10. Write an audit event for sensitive access and all access mutations.

JWT scopes may be retained as a coarse compatibility layer during migration, but they must not independently grant access after RBAC cutover.

## 11. Required negative tests

- Disabled account with valid signed token → 403.
- Inactive tenant → 403.
- No role assignment → 403.
- Revoked or expired grant → 403.
- Role exists but permission mapping absent → 403.
- Circle A grant accessing circle B member → 403.
- Circle-scoped role accessing tenant-wide personal member list → 403 or a filtered response, according to approved policy.
- User removed from case assignment accessing restricted case evidence → 403.
- Self-approval of privileged access → 403.
- Same person attempting both transaction creation and approval → deny under separation-of-duties policy.
- Database authorization lookup unavailable → fail closed.
- Cross-tenant IDs in request path/body → no data disclosure.

## 12. Governance decisions required before implementation

The union's competent body must approve:
- Role catalogue and appointing authority.
- Who may request, approve, grant, suspend and revoke access.
- Circle-level approver and central oversight model.
- Privileged roles and dual-approval threshold.
- Access expiry and review cadence.
- Case-specific access rules.
- Emergency access process.
- Audit retention and privacy controls.

## 13. Implementation boundary

This document is a workflow design only. It does not create users, grant roles, change authentication, add database tables, or enable production access. Implementation must follow a separate reviewed migration, test plan, and deployment approval.
