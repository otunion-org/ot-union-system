# OT UNION CORE — Role and Permission Matrix (Review Template)

**Status:** Governance review draft. Not an approved assignment of authority.  
**Branch:** `integration/combined-platform`

## 1. Purpose

This document is the approval worksheet for the permission catalogue. It does not grant access. Role names and permissions must be approved by the union's competent governing body before they are seeded or assigned.

## 2. Existing permission strings observed in backend code

The current routers use JWT scope checks. The following exact strings were confirmed in the inspected source files:

| Module | Existing scope | Current route usage |
|---|---|---|
| Documents | `documents:read` | List, deadline summary, history |
| Documents | `documents:write` | Create, update status, update owner |
| Governance | `governance:read` | List tasks, task summary |
| Governance | `governance:tasks:write` | Create/update task progress |
| Governance | `governance:tasks:review` | Review task completion |
| Disputes | `disputes:read` | Read cases and hearings |
| Disputes | `disputes:write` | Create cases, update case status |
| Disputes | `disputes:hearings:write` | Schedule/update hearings |

These are current token scopes, not yet a database-backed RBAC catalogue. Their presence in a token must not be treated as proof of a governance-approved role assignment.

## 3. Proposed permission catalogue for review

| Permission code | Meaning | Sensitivity | Approval question |
|---|---|---|---|
| `documents:read` | Read ordinary registered documents | Internal | Which roles need it? |
| `documents:write` | Create and update ordinary documents | Internal | Who may create and change? |
| `documents:assign` | Assign document responsibility | Internal | Separate from general write? |
| `documents:restricted:read` | Read restricted legal/personnel evidence | Restricted | Which named office holders? |
| `governance:read` | Read governance tasks and summaries | Internal | All committee members or selected roles? |
| `governance:tasks:write` | Create/update assigned governance tasks | Internal | Which roles? |
| `governance:tasks:review` | Review completed tasks | Internal | Should reviewer differ from assignee? |
| `governance:decisions:approve` | Record/approve formal decisions | Restricted | Which body has authority? |
| `disputes:read` | Read ordinary dispute case metadata | Restricted | Committee-wide or case team only? |
| `disputes:write` | Create/update dispute workflow | Restricted | Who may change case status? |
| `disputes:hearings:write` | Schedule and update hearings | Restricted | Who may act for the commission? |
| `legal:source:manage` | Maintain legal source register metadata | Internal | Who validates current text? |
| `legal:assessment:review` | Review collective-agreement compliance assessment | Restricted | Legal reviewer / authorized committee? |
| `finance:read` | Read financial reports | Restricted | Board, audit committee, accountant? |
| `finance:write` | Record financial transactions | Highly restricted | Segregation of duties required |
| `finance:approve` | Approve payments/transactions | Highly restricted | Two-person approval required? |
| `membership:aggregate:read` | Read anonymized membership aggregates | Internal | What minimum group size prevents re-identification? |
| `membership:personal:read` | Read identifiable member data | Highly restricted | Necessity and lawful basis required |
| `access:roles:grant` | Grant roles and permissions | Highly restricted | Independent approver required? |
| `access:roles:revoke` | Revoke roles and permissions | Highly restricted | Emergency revocation authority? |
| `audit:read` | Read security and governance audit events | Restricted | Who reviews access logs? |

Proposed codes are candidates only. They must be reconciled against every router before implementation; adding a permission to this table does not mean an endpoint currently enforces it.

## 4. Role catalogue approval worksheet

Do not infer roles from job titles. Enter the union's formally approved role names and authority sources.

| Role code (to approve) | Appointed/elected by | Authority source | Start/end term | Can grant access? |
|---|---|---|---|---|
| `[TO BE APPROVED]` |  |  |  |  |
| `[TO BE APPROVED]` |  |  |  |  |
| `[TO BE APPROVED]` |  |  |  |  |
| `[TO BE APPROVED]` |  |  |  |  |

## 5. Role-to-permission decision sheet

For each role and permission, record one of:
- **ALLOW** — explicitly approved.
- **DENY** — explicitly not allowed.
- **CONDITIONAL** — requires circle scope, case assignment, dual approval, or another recorded condition.
- **UNDECIDED** — must remain unavailable until approved.

| Role | Permission | Decision | Scope | Conditions / approval reference |
|---|---|---|---|---|
| [role] | [permission] | UNDECIDED | Tenant / Circle |  |
| [role] | [permission] | UNDECIDED | Tenant / Circle |  |

No role receives broad access by default. Missing matrix entries resolve to DENY.

## 6. Separation-of-duties rules to decide

1. A person who creates a payment should not be the sole approver of that payment.
2. A task assignee should not be the sole reviewer of their own completion where independent review is required.
3. Role grant/revocation should be auditable with actor, reason, timestamp and target account.
4. Privileged access should have an expiry or periodic review date.
5. Restricted case evidence should be granted by case assignment or explicit authorization, not merely by general committee membership.
6. Circle-scoped roles must not access another circle's identifiable member records.
7. Aggregate reports must apply minimum-group thresholds approved by the data protection policy.

These are proposed controls for governance review, not statements that they are already implemented.

## 7. Approval record

Before implementation, attach:
- Governing body decision/minutes reference.
- Approved role catalogue and role descriptions.
- Approved permission matrix version.
- Effective date and review date.
- Names or account identifiers of authorized approvers (store securely in the system; do not put personal data in this public repository).
- Legal/privacy review reference.

## 8. Implementation acceptance criteria

- Every protected route maps to a documented permission code.
- Unknown permission and missing role mapping deny access.
- Tenant and circle scope are checked server-side.
- Sensitive records have explicit classification and access checks.
- Grant, revoke and approval actions create append-only audit events.
- Automated tests cover allow and deny paths, including cross-tenant and cross-circle attempts.
- No production identity provider or real member data is configured before the controls pass review.
