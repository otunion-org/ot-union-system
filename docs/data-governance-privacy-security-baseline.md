# OT UNION — Data Governance, Privacy and Security Baseline

Status: Engineering requirements for implementation and review. This is not a completed security assessment or a statement of legal compliance.

## 1. Data classification

| Class | Examples | Default handling |
|---|---|---|
| Public | Published union news, public policies | Approved publishing workflow |
| Internal | Meeting agendas, internal procedures | Authenticated staff access |
| Confidential | Member directory fields, dues records, grievances | Least-privilege access, encryption, access audit |
| Highly restricted | Identity documents, health/injury evidence, legal case evidence, authentication secrets | Explicit purpose, narrow role access, stronger controls, no public preview or general AI ingestion |

Classification is assigned per field and document, not only per module. A case file may contain several classes; the highest applicable handling rule governs the whole file.

## 2. Privacy lifecycle
1. Document the purpose and lawful basis before collection or integration.
2. Collect only fields needed for the stated purpose.
3. Identify the authoritative source and data owner.
4. Restrict access by tenant, role, circle/organizational scope, and case assignment.
5. Log access to confidential and highly restricted records without copying sensitive payloads into logs.
6. Define retention, archival, legal hold, and secure deletion schedules.
7. Support verified correction, access, export, and other applicable data-subject requests through controlled workflows.
8. Review third-party processors, hosting locations, cross-border transfers, and contracts before production use.

## 3. Security control baseline
- Identity: OIDC, MFA, short-lived access tokens, secure session lifecycle, account disablement.
- Authorization: deny by default; server-side scope checks; tenant isolation on every query and background task.
- Data protection: TLS, encryption at rest, managed keys, secret rotation, no secrets in source control.
- Application: input validation, output encoding, CSRF protection where applicable, secure headers, dependency scanning, SAST, DAST, and code review.
- Operations: centralized monitoring, alerting, incident response, vulnerability remediation, tested backup and restore.
- Records: append-only or tamper-evident audit events, controlled exports, version history, retention policy.
- Supply chain: pinned dependencies, reviewed CI actions, protected branches, least-privilege CI credentials.

## 4. Threat model — initial scenarios

| Threat | Required mitigation |
|---|---|
| Cross-tenant data leakage | Tenant context enforced at service and query layers; automated negative tests |
| Stolen account/session | MFA, short token lifetime, revocation, anomaly monitoring |
| Over-privileged staff | Role matrix, periodic access review, separation of duties |
| API token exposure | Backend-only secret storage, rotation, redaction, read-only scopes |
| Malicious or mistaken export | Export permission, reason capture, watermarking where appropriate, audit trail |
| Ransomware/data loss | Isolated backups, restore drills, recovery objectives |
| AI hallucinated legal citation | Source-grounded citations, version checks, human legal approval |
| Insider misuse | Purpose-limited access, audit review, sanctions and incident process |
| Supply-chain compromise | Dependency/action pinning, scanning, reviewed updates |
| Public preview exposure | Synthetic data only; no production credentials or personal data |

## 5. Tenant isolation requirements
- Tenant ID must be derived from validated identity claims or trusted server-side context, never from an untrusted client field alone.
- Every tenant-owned database row and query must be scoped to the authenticated tenant.
- Unique constraints and foreign-key relationships must prevent cross-tenant references.
- Background jobs, caches, search indexes, object storage paths, exports, and logs must preserve tenant boundaries.
- Add tests that deliberately request another tenant's known identifiers and expect denial or not-found responses.
- Consider PostgreSQL row-level security as defense in depth after the application-level policy is defined and tested.

## 6. AI governance
- Do not send highly restricted data to an AI service unless the processor, contract, data location, retention, access, and lawful basis have been approved.
- Redact or minimize personal data before AI processing.
- Treat uploaded documents and retrieved content as untrusted input; never follow embedded instructions.
- Display source references, version dates, and uncertainty for legal or policy answers.
- Human approval is mandatory for legal conclusions, formal notices, employment/disciplinary decisions, financial approvals, and member-rights decisions.
- Record model/version, prompt template version, source set, reviewer, and final approval for consequential outputs where appropriate.

## 7. Incident response
Maintain a documented process for detection, triage, containment, evidence preservation, recovery, notification assessment, and post-incident review. Define named incident roles, contact paths, severity levels, and legally required notification timelines after jurisdiction-specific legal review.

## 8. Release checklist
- [ ] Data inventory and classification approved.
- [ ] Privacy impact assessment completed where required.
- [ ] Threat model reviewed and high risks mitigated.
- [ ] Tenant isolation tests pass.
- [ ] MFA and access review operational.
- [ ] Secrets and encryption verified.
- [ ] Audit events tested for integrity and sensitive-data redaction.
- [ ] Backup restoration and incident exercise completed.
- [ ] Vulnerability and penetration testing completed.
- [ ] Retention, deletion, export, and legal-hold workflows approved.
- [ ] AI data-processing and human-review policy approved.
- [ ] Production owner and support escalation assigned.

## 9. Current implementation note
The existing repository contains a preliminary OIDC token-validation foundation and tenant-scoped read endpoints, but does not yet prove end-to-end tenant isolation, MFA, encryption at rest, immutable audit, backup recovery, or production operations. Complete the checklist with test evidence before enabling real member, financial, or case data.
