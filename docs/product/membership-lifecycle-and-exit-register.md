# Membership lifecycle and exit register

## Purpose

Provide one auditable lifecycle for membership requests and status changes without creating a second membership registry. OT Union Hub remains the authoritative source for member identity, membership number, membership status, and QR credentials.

## Lifecycle states

The portal may display the following normalized states, but must not independently assert a legal membership status unless it is confirmed by the Hub or an authorized decision under the union's governing documents:

- `active`: Hub confirms current membership.
- `exit_requested`: a request to leave has been received and is awaiting review; this is not an effective exit.
- `exit_confirmed`: exit has been confirmed by the authorized process and reflected by the Hub.
- `suspended`: only where the union's governing documents and applicable law authorize this state and the Hub supports it.
- `rejoined`: display label for a person whose current Hub status is active after a previously confirmed exit. Preserve the prior exit and rejoining events; do not create a new person record.
- `unknown` / `sync_pending`: Hub status cannot currently be verified. Never treat this as active or exited by assumption.

The portal must not invent a suspension or expulsion mechanism. The available states and decision authority must be reconciled with the union charter, membership rules, and applicable law before production.

## Member-initiated request

1. Authenticated member submits an exit request linked to the stable opaque Hub member ID.
2. Capture request timestamp, channel, selected reason category (optional), free-text explanation (optional), and acknowledgement.
3. Show the request reference and status to the member.
4. Permit withdrawal while pending if the governing rules allow it.
5. Route to an authorized reviewer. A request alone must not change Hub membership status.
6. Reviewer records decision, authority/document reference, decision timestamp, and reason. A reviewer must not approve their own request.
7. After a confirmed decision, update status only through an owner-approved Hub API. If no such API exists, record the decision as awaiting Hub update and reconcile through an approved administrative process.
8. Confirm completion only after Hub returns the resulting authoritative status.

## Required data model

Use a lifecycle event/request table linked to the existing local Hub-member mapping, not a second member profile:

- tenant_id
- opaque hub_member_id (stable, unique within Hub tenant)
- request_id
- request_type
- reason_code (optional)
- explanation_secure_ref (optional; avoid storing sensitive narrative in ordinary logs)
- requested_at
- requested_by_subject
- decision (pending / approved / rejected / withdrawn)
- decided_at
- decided_by_subject
- authority_reference
- hub_sync_state (not_required / pending / succeeded / failed)
- hub_confirmed_status
- hub_confirmed_at
- created_at / updated_at

Maintain append-only lifecycle events for submission, withdrawal, decision, sync attempt, sync success/failure, and correction. Corrections must add a new event; never erase the original decision trail.

## Reporting

Dashboards should distinguish:
- active members confirmed by Hub;
- pending exit requests;
- exits confirmed by Hub;
- rejoined members (current active status with prior confirmed exit event);
- records awaiting Hub reconciliation;
- counts by circle and period, using the circle assignment effective at the relevant event date where available.

Do not count pending requests as exits. Do not count unknown or stale statuses as active. Every report must show its data-as-of timestamp and Hub sync freshness.

## Access and privacy

- Members can see only their own request and history.
- Circle leads can see only authorized records for their assigned circle.
- Committee-wide access requires an active, formally granted role.
- Restrict free-text reasons; do not expose them in aggregate dashboards.
- Keep access, decisions, exports, and Hub synchronization attempts in an audit trail.
- Apply retention and deletion rules approved by the union and applicable law. Do not retain personal data indefinitely by default.
- Do not display exited members on a public list or expose the reason for exit.
- A membership exit must not automatically delete historical financial, governance, or legally required records; each record class follows its own retention basis.

## Integration and acceptance criteria

- No portal endpoint creates a member or generates a membership number / QR.
- Every request resolves to an existing Hub member reference.
- Duplicate requests are idempotently detected.
- Pending requests never change authoritative membership status.
- Exit is reported as confirmed only after Hub confirmation or an explicitly approved reconciliation record.
- Hub outage results in a visible sync-pending state, not a guessed status.
- Cross-tenant and cross-circle access is denied server-side.
- Member request, decision, and sync actions are auditable.
- Synthetic-data tests cover pending, approved, rejected, withdrawn, Hub failure, duplicate request, rejoin, and access boundaries.

## Decisions required before production

The union must approve:
1. Which body/person receives and decides exit requests.
2. Whether and when a pending request may be withdrawn.
3. Valid reason categories and whether reasons are optional.
4. Applicable effective date and notice requirements under governing rules and law.
5. Who may see identifiable records and for how long.
6. Whether suspension is a valid membership state at all.
7. The Hub API write contract, if any, and reconciliation owner.

Until these decisions and the Hub API contract are approved, implement this as a requirements and workflow design only; do not activate status-changing operations.
