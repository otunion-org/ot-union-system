# OT UNION finance module — functional and control specification

## Purpose

Provide the elected leadership and authorized finance officers with a traceable view of union income, expenditure, budgets, dues summaries, approvals, and financial reports. This specification is not an accounting opinion and does not replace statutory bookkeeping, tax, audit, or bank records.

## Scope and source-of-truth rules

- The membership application remains the source of truth for membership and member-level dues history.
- OT UNION management may consume approved aggregate dues data through a read-only integration. It must not independently assess, collect, waive, or alter a member's dues.
- The union's accounting ledger is the source of truth for recorded union income and expenditure only after finance policy, role separation, and migration design are approved.
- Bank statements, invoices, receipts, contracts, and approved payment instructions remain supporting evidence. A dashboard total is never proof of payment by itself.

## Functional areas

1. **Overview:** opening balance, income, expenditure, closing balance, budget variance, and un reconciled items by reporting period.
2. **Income:** dues transfers received as aggregate batches, grants, donations, interest, and other approved income categories.
3. **Expenditure:** approved operational expenses, payroll-related expenses, equipment, media/content operations, travel, training, and other governed categories.
4. **Budget:** annual and monthly allocations, approved revisions, committed amounts, actuals, and variance explanations.
5. **Reconciliation:** match ledger entries against bank statement lines and supporting documents; flag unmatched or duplicate items.
6. **Reporting:** monthly, quarterly, annual, category, project, and circle-level aggregate reports. Personal member payment details are excluded from leadership dashboards unless a narrowly scoped lawful purpose is approved.
7. **Audit:** preserve actor, timestamp, action, record identifier, approval chain, and document hash/reference. Do not overwrite posted transactions.

## Approval and segregation of duties

- A preparer must not be the sole approver of their own transaction.
- Configure amount-based approval thresholds in union policy; do not hard-code monetary limits before the committee formally approves them.
- Separate roles: finance preparer, reviewer, approver, auditor/read-only, and system administrator.
- Posted transactions are corrected by linked reversal/adjustment entries, never silent edits or deletion.
- Period closing requires an authorized reviewer and records a close event. Reopening requires a separate elevated approval and reason.

## Minimum transaction data model (design only)

- Tenant and unique transaction ID.
- Transaction date, accounting period, direction (income/expense), category code.
- Amount in MNT stored as integer tugriks; currency code.
- Short description and counterparty type; avoid unnecessary personal data.
- Supporting document reference and integrity hash.
- Status: draft, submitted, approved, rejected, posted, reversed.
- Created by, submitted by, approved by, posted by, and timestamps.
- Optional project/circle reference for aggregate reporting, not member assignment.

## Security and privacy

- Require MFA for financial approvers when identity provider supports it.
- Enforce tenant scope and finance-specific scopes for every endpoint.
- Encrypt backups and sensitive documents; restrict downloads and log exports.
- Never place bank credentials, API tokens, or member personal payment details in source control or browser code.
- Keep an immutable audit trail and retention schedule approved by the union.
- Use aggregate dues data from OT Union Hub only after Alpha Fox supplies the official API contract and read-only access.

## Implementation gates

Before writing production ledger records:
1. Approve the union's chart of accounts and accounting period policy.
2. Approve approval thresholds and role assignments.
3. Confirm source documents and evidence retention rules.
4. Design and review database migrations and backup/restore.
5. Test duplicate prevention, reversal, reconciliation, period close, and audit history.
6. Complete security and accounting review.

## Current status

Design specification only. No live finance ledger, dues sync, or real financial data storage is enabled.
