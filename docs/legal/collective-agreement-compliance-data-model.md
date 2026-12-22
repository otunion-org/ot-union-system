# Collective Agreement Compliance Data Model — Design Draft

**Status:** Architecture/design draft. Not a database migration, legal opinion, or approved production configuration.  
**Branch:** `integration/combined-platform`

## 1. Purpose

Define a tenant-safe data model for tracking the implementation of a collective agreement at provision level. The model must distinguish the agreement text, the obligation derived from a clause, evidence, an assessment, and a follow-up action. It must not convert an allegation or missing evidence into a finding of breach.

## 2. Existing repository structures reviewed

At the reviewed branch commit, `backend/app/models.py` already contains tenant-scoped `Tenant`, `Document`, `AuditEvent`, `GovernanceMeeting`, `GovernanceDecision`, `GovernanceTask`, `DisputeCase`, and related records. `Document` supports a tenant-scoped reply link; `GovernanceTask` links to a decision. Existing routers use tenant filters and scope dependencies.

The current models do **not** provide a collective-agreement-specific version, clause, obligation, evidence-link, assessment, or review-history model. Existing `Document`, `AuditEvent`, and `GovernanceTask` should be reused through references rather than duplicated.

## 3. Proposed entities

### 3.1 CollectiveAgreement

One agreement instrument for a tenant.

Fields:
- `id`, `tenant_id`
- `agreement_code`, `title`
- `employer_name`, `union_party_label`
- `signed_on`, `registered_on`, `effective_from`, `effective_until`
- `language_precedence` (for this instrument, Mongolian text prevails as stated in clause 10.7)
- `status` (draft, active, expired, superseded)
- `created_at`, `created_by_subject`

Use a unique constraint on `(tenant_id, agreement_code)`.

### 3.2 AgreementVersion

Immutable version/snapshot of the instrument text.

Fields: `id`, `tenant_id`, `agreement_id`, `version_label`, `source_document_ref`, `source_file_hash`, `language`, `verified_status`, `verified_by_subject`, `verified_at`, `created_at`.

Do not overwrite a signed agreement snapshot. An amendment or replacement creates a new version and preserves the prior version. Store the source file in approved secure file storage; store only its stable reference and cryptographic hash in the database.

### 3.3 AgreementClause

A clause or subclause transcribed from a specific version.

Fields: `id`, `tenant_id`, `agreement_version_id`, `clause_number`, `parent_clause_id`, `heading`, `source_text`, `page_from`, `page_to`, `transcription_status`, `reviewed_by_subject`, `reviewed_at`.

Unique key: `(tenant_id, agreement_version_id, clause_number)`.

Clause text must be traceable to the exact source page and version. OCR or AI-extracted text remains unverified until a human checks it against the source.

### 3.4 AgreementObligation

An operational obligation linked to one or more clauses.

Fields: `id`, `tenant_id`, `agreement_version_id`, `obligation_code`, `title`, `obligation_description`, `duty_holder` (employer, union, joint, employee, other), `trigger_type`, `trigger_description`, `frequency`, `due_rule_text`, `required_output`, `verification_method`, `legal_review_status`, `active_status`.

Use a junction table `obligation_clauses` for many-to-many links. Do not store a calculated legal deadline as authoritative unless the triggering facts, applicable calendar rule, and legal verification are recorded.

### 3.5 EvidenceRecord and EvidenceLink

EvidenceRecord stores metadata only: `id`, `tenant_id`, `evidence_type`, `title`, `secure_storage_ref`, `content_hash`, `recorded_at`, `recorded_by_subject`, `classification`, `retention_policy_ref`.

EvidenceLink links evidence to a clause, obligation, assessment, or follow-up task: `id`, `tenant_id`, `evidence_id`, `target_type`, `target_id`, `link_purpose`, `created_at`, `created_by_subject`.

Keep sensitive employee or medical details outside general compliance records. Apply least-privilege access to underlying evidence. Evidence metadata must not expose private content through ordinary list endpoints.

### 3.6 ComplianceAssessment

A dated assessment of implementation for an obligation, not a mutable truth flag.

Fields: `id`, `tenant_id`, `obligation_id`, `assessment_period_from`, `assessment_period_to`, `status`, `finding_summary`, `evidence_sufficiency`, `employer_response_summary`, `union_position_summary`, `assessed_by_subject`, `assessed_at`, `legal_review_status`, `supersedes_assessment_id`.

Controlled statuses:
- `not_assessed`
- `evidence_requested`
- `evidence_incomplete`
- `under_review`
- `implemented`
- `partially_implemented`
- `not_implemented`
- `disputed`
- `not_applicable`

A status of `not_implemented` requires a recorded assessment basis and evidence references. `disputed` is appropriate where the parties' positions differ. Do not infer breach solely because a document has not yet been uploaded.

### 3.7 AssessmentReviewEvent

Append-only review history: `id`, `tenant_id`, `assessment_id`, `event_type`, `previous_status`, `new_status`, `note`, `actor_subject`, `occurred_at`, `evidence_ref`.

Corrections should create a new event or superseding assessment; do not erase the historical record.

## 4. Links to existing modules

- `Document`: use its UUID as a reference for incoming/outgoing correspondence, requests for information, notices, and replies.
- `GovernanceMeeting` / `GovernanceDecision`: reference the meeting and decision authorizing the union's position or action.
- `GovernanceTask`: create a task only after a responsible body/person, scope, and due date are assigned; link it to the relevant assessment/obligation through a junction table.
- `DisputeCase`: link only when a matter has formally entered the dispute workflow. A compliance concern is not automatically a dispute.
- `AuditEvent`: record create/update/status/assignment and evidence-link events, without placing sensitive evidence content in audit payloads.

For cross-table references, prefer explicit foreign keys and tenant-composite constraints over unrestricted string references wherever feasible.

## 5. Tenant isolation and authorization

Every new business table must include `tenant_id`. Use composite foreign keys to prevent cross-tenant references, following patterns already present in `GovernanceDecision`, `GovernanceTask`, and `Document`.

Suggested permissions (names are proposals, not active grants):
- `agreement:read`
- `agreement:manage`
- `agreement:clause_verify`
- `compliance:assess`
- `compliance:review`
- `evidence:link`
- `evidence:restricted_read`

Do not rely on frontend hiding. Enforce authorization in backend routes and service functions. Circle-level or restricted-evidence permissions must be explicitly checked. The existing role-assignment table is not, by itself, proof that these permissions are enforced.

## 6. Workflow

1. Register the agreement and its immutable source version.
2. Verify the source file identity/hash and the Mongolian controlling text.
3. Enter clauses with exact numbering and page references.
4. Have a human reviewer verify each transcribed clause.
5. Derive obligations and record the clause link and interpretation/review state.
6. Define the assessment period, responsible reviewer, evidence request, and verification method.
7. Record evidence references and the employer/union positions separately.
8. Complete an assessment with a reasoned status and supporting evidence.
9. If action is required, create a governance task or formal dispute case through its own approval/workflow.
10. Preserve review events and produce a report that distinguishes verified facts, missing evidence, disputed positions, and legal conclusions.

## 7. Reporting

Reports should show, at minimum:
- Total obligations by agreement chapter and duty holder.
- Assessments by status and period.
- Obligations awaiting evidence or review.
- Overdue internal follow-up tasks (separate from legal deadlines).
- Disputed items with each party's position and linked correspondence.
- Clause transcription/review coverage.
- Change history and source version.

Never label the agreement as a whole “97.6% implemented” unless the calculation method, denominator, assessment date, evidence threshold, and treatment of disputed/not-applicable clauses are visible.

## 8. Acceptance criteria before migration

- All tables have tenant ownership and tested cross-tenant denial.
- Agreement versions and source hashes are immutable.
- Clause numbers are unique per version and retain source page references.
- Every obligation links to at least one verified clause.
- Assessment status changes preserve history and actor identity.
- Evidence access is classified and authorized server-side.
- A missing evidence item cannot automatically become a breach finding.
- Document, meeting, decision, task, and dispute links are tenant-safe.
- API tests cover authorized, unauthorized, cross-tenant, and invalid-state cases.
- Migration upgrade/downgrade and SQLite/PostgreSQL behavior are tested.
- Legal reviewers validate the obligation definitions and any deadline logic before operational use.

## 9. Implementation sequence

1. Close authentication/authorization gaps and test role enforcement.
2. Add agreement, version, and clause tables.
3. Add obligation and obligation-clause links.
4. Add evidence metadata and controlled linking.
5. Add assessment and append-only review events.
6. Add read/report endpoints, then write endpoints with permission tests.
7. Integrate governance tasks and dispute cases after the core model is stable.

**No migration or production change is authorized by this design document.**
