# Backend Route-to-Permission Inventory

**Status:** Source-code inventory for security review; not a production security certification.  
**Reviewed branch:** `integration/combined-platform`  
**Purpose:** Establish a complete, testable mapping between currently registered API routes and their present JWT scope dependencies before database-backed RBAC is implemented.

## 1. Important interpretation

The scope strings below are the exact dependencies observed in the router source. They are not proof that a role has been approved to receive the scope. Current authorization is based on JWT scopes in `app/security.py`; the database role-assignment model is not yet the effective permission source.

All routes listed below use tenant IDs derived from the validated principal in their query or write path where inspected. This is useful tenant isolation, but it is not the same as circle-level authorization or record-classification enforcement.

## 2. Route inventory

| Router / area | HTTP method and route | Current scope | Proposed RBAC permission | Review note |
|---|---|---|---|---|
| Members | GET `/members` | `members:read` | `membership:personal:read` or separate safe list permission | Personal data exposure must be minimized |
| Members | GET `/members/{member_id}` | `members:read` | `membership:personal:read` | Verify field-level response filtering |
| Members | POST `/members` | `members:write` | `membership:record:create` | Verify source-of-truth / OT Union Hub integration |
| Members | PATCH `/members/{member_id}/status` | `members:write` | `membership:status:change` | Sensitive lifecycle change; audit reason |
| Members | PATCH `/members/{member_id}/circle` | `members:write` | `membership:circle:assign` | Must enforce circle scope and authorized transfer |
| Circles | GET `/circles` | `circles:read` | `circles:read` | Tenant-wide directory vs circle-limited view decision |
| Circles | POST `/circles` | `circles:write` | `circles:create` | Governance-approved authority |
| Circles | PATCH `/circles/{circle_id}` | `circles:write` | `circles:update` | Tenant and target-circle checks |
| Documents | GET `/documents` | `documents:read` | `documents:read` | Classification and circle scope absent from scope name |
| Documents | GET `/documents/deadlines/summary` | `documents:read` | `documents:read` | Tenant-wide aggregate |
| Documents | POST `/documents` | `documents:write` | `documents:create` | Create audit event |
| Documents | PATCH `/documents/{id}/status` | `documents:write` | `documents:status:update` | Status transition policy to review |
| Documents | PATCH `/documents/{id}/owner` | `documents:write` | `documents:assign` | Owner is currently free-text subject |
| Documents | GET `/documents/{id}/history` | `documents:read` | `documents:audit:read` | History may reveal sensitive actions |
| Governance meetings | GET `/governance/meetings` | `governance:read` | `governance:meetings:read` | Attendance / minutes confidentiality review |
| Governance meetings | POST `/governance/meetings` | `governance:write` | `governance:meetings:create` | Formal meeting record |
| Governance meetings | PATCH `/governance/meetings/{id}/status` | `governance:write` | `governance:meetings:status:update` | Workflow validation |
| Governance meetings | POST `/governance/meetings/{id}/decisions` | `governance:decisions:write` | `governance:decisions:create` | Do not conflate create with approve |
| Governance meetings | GET `/governance/meetings/{id}/decisions` | `governance:read` | `governance:decisions:read` | Decision visibility |
| Governance meetings | PATCH `/governance/decisions/{id}/status` | `governance:decisions:write` | `governance:decisions:status:update` | Formal decision status |
| Governance meetings | POST `/governance/meetings/{meeting_id}/attendance` | `governance:write` | `governance:attendance:create` | Confirmed from multiline decorator; attendance is personal data |
| Governance meetings | GET `/governance/meetings/{id}/attendance` | `governance:read` | `governance:attendance:read` | Attendance data is personal data |
| Governance tasks | GET `/governance/tasks` | `governance:read` | `governance:tasks:read` | Tenant-wide list currently |
| Governance tasks | POST `/governance/tasks/decisions/{decision_id}` | `governance:tasks:write` | `governance:tasks:create` | Requires same-tenant decision |
| Governance tasks | PATCH `/governance/tasks/{task_id}/progress` | `governance:tasks:write` | `governance:tasks:update` | Assignment and evidence update |
| Governance tasks | GET `/governance/tasks/summary` | `governance:read` | `governance:tasks:summary:read` | Tenant-wide aggregate |
| Governance tasks | PATCH `/governance/tasks/{task_id}/review` | `governance:tasks:review` | `governance:tasks:review` | Independent reviewer policy |
| Disputes | GET `/disputes` | `disputes:read` | `disputes:case:read` | Restricted case data |
| Disputes | POST `/disputes` | `disputes:write` | `disputes:case:create` | Secure evidence reference |
| Disputes | GET `/disputes/{case_id}` | `disputes:read` | `disputes:case:read` | Case assignment access needed |
| Disputes | PATCH `/disputes/{case_id}/status` | `disputes:write` | `disputes:case:status:update` | Workflow transitions |
| Disputes | POST `/disputes/{case_id}/hearings` | `disputes:hearings:write` | `disputes:hearing:create` | Commission authority |
| Disputes | GET `/disputes/{case_id}/hearings` | `disputes:read` | `disputes:hearing:read` | Case assignment access needed |
| Disputes | PATCH `/disputes/{case_id}/hearings/{hearing_id}` | `disputes:hearings:write` | `disputes:hearing:update` | Hearing workflow |
| Disputes | GET `/disputes/{case_id}/deadlines` | `disputes:read` | `disputes:deadline:read` | Legal deadline metadata |
| Audit | GET `/audit-events` | `audit:read` | `audit:read` | Confirmed router prefix; high sensitivity, restrict access |
| AI | GET `/ai/agents` | `ai:use` | `ai:agents:read` | Do not expose internal agent configuration unnecessarily |
| AI | POST `/ai/ask` | `ai:use` | `ai:ask` | Input classification and data leakage controls required |


| Disputes | POST `/disputes/{case_id}/deadlines` | `disputes:deadlines:write` | `disputes:deadline:create` | Deadline basis and due date require legal verification |
| Disputes | PATCH `/disputes/{case_id}/deadlines/{deadline_id}/filed` | `disputes:deadlines:write` | `disputes:deadline:file` | Filing evidence and timestamps must be auditable |

## 3. Confirmed design gaps

1. **JWT scope is the current gate.** Database-backed role assignment and role-to-permission resolution are not yet wired into `require_scope`.
2. **Circle authorization is not visible in these route dependencies.** Tenant filtering alone does not limit a circle leader to their circle.
3. **Sensitive member data needs field-level review.** A single `members:read` scope currently covers list and detail endpoints.
4. **Dispute cases need case-level assignment controls.** Tenant membership alone is too broad for restricted legal evidence.
5. **Attendance and audit data require restricted access.**
6. **Document owner assignment is not yet an account-directory foreign key.** A free-text subject must not be treated as a verified active user.
7. **Decision creation and decision approval must remain separate permissions.** A route that records a decision must not automatically imply authority to approve it.
8. **Governance attendance creation route is now confirmed** as `POST /governance/meetings/{meeting_id}/attendance`; it uses `governance:write` today and should receive a distinct attendance-create permission in the RBAC design.

## 4. Implementation acceptance criteria

- Every registered route has exactly one documented permission or an explicitly documented public status.
- Every permission maps to an approved role and scope rule.
- Permission checks resolve an active user account and active tenant from the database.
- Circle-scoped access checks the target record's circle on both read and write.
- Case-restricted evidence checks case assignment / explicit access.
- Response schemas exclude fields not required by the caller's permission.
- Cross-tenant and cross-circle negative tests exist for each resource family.
- Every sensitive read/write is auditable according to the approved audit policy.
- Token scopes alone cannot bypass a missing or revoked database grant after RBAC cutover.
- No route is declared production-ready until the identity provider and all required authorization tests are configured and passed.

## 5. Safe rollout

1. Complete exact route extraction for multiline decorators and all routers.
2. Agree on the final permission vocabulary; preserve old scope aliases only during a controlled migration.
3. Add RBAC resolution service and tests, without enabling it in production.
4. Add circle and case assignment checks.
5. Migrate low-risk read routes first, then write routes.
6. Run backend tests and security negative tests.
7. Only then configure the identity provider and enable real-user access under a separately approved deployment plan.
