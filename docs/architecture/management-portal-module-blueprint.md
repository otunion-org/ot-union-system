# OT UNION Management Portal — module blueprint

Status: design baseline for implementation; not a production data model.
Scope: five priority modules, with OT Union Hub remaining the membership system of record.

## 1. Product boundary

The portal manages committee work and organizational accountability. It does not register members, issue membership numbers, create QR credentials, or replace OT Union Hub.

Primary workflow:
Meeting → Decision → Task → Responsible owner → Progress/evidence → Report.

Document workflow:
Incoming/outgoing document → Registration → Assigned owner → Due date → Response/action → Closure.

## 2. Five priority modules

### 2.1 Document management

Document classes:
- Incoming correspondence
- Outgoing correspondence
- Internal memorandum
- Official decision / resolution
- Agreement and amendment
- Evidence / attachment
- Reference material

Minimum record:
- Document ID and registration number
- Direction and document type
- Subject, summary, sender, recipient
- Received/issued date, registered date
- Confidentiality classification
- Responsible circle / team / person
- Response deadline and status
- Related meeting, decision, task, agreement
- File metadata, version, checksum
- Created/updated by and audit timestamps

Statuses: Draft, Registered, Assigned, In progress, Awaiting response, Completed, Archived, Cancelled.

Controls: immutable registration number; version history; duplicate warning; deadline reminders; restricted access for confidential attachments.

### 2.2 Meetings and decisions

Meeting record:
- Meeting ID, type, title, date/time, location or online link
- Convenor, secretary, invited participants
- Agenda items and supporting documents
- Attendance and apologies
- Minutes, attachments, approval state

Decision record:
- Decision ID, exact resolution text, approval date
- Meeting reference and agenda item
- Responsible owner, due date, expected outcome
- Related document / plan / task

Task lifecycle: Open → Assigned → In progress → Blocked → Submitted for review → Accepted / Reopened → Closed.

A decision is not considered implemented merely because a task is marked complete: evidence and reviewer acceptance are required.

### 2.3 Cooperation management

Partner organization record:
- Organization name and type
- Official contact channels and authorized contact
- Cooperation area and relationship owner
- Agreement / memorandum references
- Joint activities, meetings, deliverables
- Validity dates, renewal / expiry reminders
- Status and interaction history

Do not store personal contact details unless necessary and authorized. Restrict confidential negotiation documents.

### 2.4 Work reports

Report types:
- Staff / role report
- Workgroup report
- Circle report (nine circles; do not rename as districts)
- Monthly, quarterly, annual report
- Committee consolidated report
- Special / incident report

Report sections:
- Reporting period and author
- Planned activity and linked plan item
- Actual result and measurable indicator
- Evidence / document links
- Delays, risks, reason and corrective action
- Reviewer, review date, approval status

Reports should aggregate approved operational data. Do not expose member-level personal information in general reports.

### 2.5 Work plans

Plan hierarchy:
Annual → Quarterly → Monthly → Activity / task.

Each item:
- Objective and expected result
- KPI / measurement method and target
- Owner and supporting team / circle
- Start date, due date, milestones
- Budget estimate and approved budget reference
- Dependencies and risk
- Progress, evidence, reviewer and status

Progress should be calculated from approved milestones or explicitly reported values; never silently infer completion.

## 3. Shared workflow and relationships

- A meeting can have multiple agenda items and decisions.
- A decision can create one or more tasks.
- A task can link to a document, plan item, partner activity and report.
- A document can be the basis for a meeting or decision.
- A plan item can be updated by tasks and evidenced in reports.
- A partner activity can have tasks, documents, meetings and outcomes.

Every task must have one accountable owner, a due date or an explicit reason for no due date, and a current status.

## 4. Roles and access model

Proposed roles (final mapping requires committee approval):
- System administrator: technical configuration; no automatic access to all confidential content.
- Committee chair: oversight and approval according to delegated authority.
- Secretary: registration, meeting administration, document routing.
- Circle lead: access to assigned circle work and reports.
- Staff / specialist: assigned tasks and permitted documents.
- Auditor / reviewer: read-only access to authorized records and audit trails.

Authorization must be enforced server-side, deny by default, and scoped by organization, circle, record classification and action. Login to OT Union Hub must not automatically grant portal permissions.

## 5. Audit and governance

Record create, view of restricted records, edit, download, approval, assignment, export and deletion attempts where appropriate. Audit entries should include actor ID, timestamp, action, object ID, outcome and request correlation ID. Never log passwords, access tokens, QR secrets or full sensitive payloads.

Prefer soft-delete / archival for business records. Legal retention and deletion periods must be approved before production.

## 6. OT Union Hub integration boundary

Phase 1 is read-only and server-to-server:
- Use opaque stable member IDs only where a workflow requires a member reference.
- Use aggregate counts by circle/status for dashboards only if the source API supports and authorizes them.
- Verify QR credentials through the source system; do not copy QR secrets.
- No duplicate member profile, registration, membership approval, certificate issuance or QR management in this portal.

Required before implementation: owner-approved OpenAPI contract, authentication and scopes, field allowlist, circle mapping, rate limits, test environment, audit and retention rules. If no supported API exists, keep the systems separate.

## 7. Delivery sequence

1. Confirm requirements, terminology, approval authority and document numbering rules.
2. Build identity, organization/circle scope, role and audit foundations.
3. Implement document register and routing.
4. Implement meetings, minutes, decisions and task conversion.
5. Implement plans and task progress.
6. Implement reports and evidence links.
7. Implement partner/cooperation records.
8. Add OT Union Hub read-only connector after API/security approval.
9. Conduct security, privacy, backup/restore and user acceptance testing.

## 8. Acceptance criteria for the first release

- No member-registration or QR-issuance feature exists in the portal.
- Incoming/outgoing documents can be registered, assigned, tracked and closed.
- Meetings can record agenda, minutes and decisions.
- Decisions can generate accountable tasks with deadlines.
- Plans show owner, target, progress and evidence.
- Reports can link to approved plans, tasks and documents.
- Circle-level access is enforced server-side.
- Restricted actions are audited.
- Demo data is synthetic; production personal data is not used in tests.
- Production activation is blocked until authentication, MFA, backups, monitoring and security review are complete.
