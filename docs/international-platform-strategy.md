# OT UNION — International Platform Strategy and Standards Baseline

Status: Strategic architecture baseline. This document defines target requirements; it is not a certification, legal opinion, or claim that controls are already implemented.

## 1. Product ambition
Build OT UNION as a secure, modular, multilingual, multi-tenant digital platform for trade unions and worker representative organizations. Oyu Tolgoi's local workers' union is the first reference organization, not a hard-coded limit on the product.

## 2. Three-layer compliance model

### Layer A — Mongolian legal compliance
For the first deployment, maintain a verified register of applicable Mongolian legislation, regulations, official guidance, the union constitution, resolutions, and collective agreements. Each source must record:
- official title and issuing authority;
- authoritative URL or controlled source file;
- article/section/provision identifiers;
- publication, effective, amendment, and repeal dates;
- version status and last verification date;
- reviewer and evidence of review.

No provision may be presented as current until checked against an authoritative source. Legal applicability must be reviewed by qualified Mongolian counsel.

### Layer B — ISO-aligned management and technology controls
Use the following standards as design references, subject to scope and applicability review:
- ISO/IEC 27001 — information security management system;
- ISO/IEC 27002 — information security controls;
- ISO/IEC 27701 — privacy information management;
- ISO 9001 — quality management and continual improvement;
- ISO 22301 — business continuity management;
- ISO/IEC 20000-1 — IT service management, where operationally relevant;
- ISO 31000 — risk management guidelines;
- ISO 15489-1 — records management.

Do not claim ISO certification or conformity without a formal gap assessment, implementation evidence, independent audit where required, and valid certification by an accredited certification body.

### Layer C — International trade union practice and interoperability
Design with reference to:
- ILO fundamental principles and rights at work and relevant ratified conventions;
- ILO guidance and standards on freedom of association and collective bargaining;
- international trade union principles on member participation, democratic governance, transparency, accountability, equality, worker safety, and representation;
- privacy-by-design, accessibility, multilingual usability, and portable data formats.

The platform must not encode one country's labour law as universal. Each tenant has its own jurisdiction, legal-source library, language, governance rules, retention policy, and configurable workflows.

## 3. Product architecture principles
1. Multi-tenant isolation: tenant-scoped data, authorization, encryption boundaries, and audit.
2. Configurable governance: organization types, branches/circles, roles, elections, committees, approval chains, and membership rules.
3. Localization: Mongolian first; architecture supports additional languages, date/time formats, scripts, currencies, and jurisdiction-specific legal content.
4. API-first integration: documented versioned APIs, OAuth2/OIDC, least-privilege scopes, webhooks, idempotency, rate limits, and integration audit.
5. Security by design: MFA, RBAC/ABAC where needed, encryption in transit and at rest, secrets management, secure development lifecycle, vulnerability management, monitoring, backups, and tested recovery.
6. Privacy by design: data minimization, purpose limitation, retention/deletion schedules, access/export controls, consent or other lawful basis as applicable, and data-subject request handling.
7. Records integrity: versioning, immutable or tamper-evident audit trails, retention schedules, evidence provenance, and controlled exports.
8. Accessibility and mobile-first UX: WCAG 2.2 AA as the target design baseline, subject to testing.
9. Interoperability and portability: documented schemas, CSV/JSON exports, stable identifiers, and tenant-controlled data export.
10. Human accountability: AI assists with search, classification, and drafting; authorized humans review and approve consequential legal, employment, financial, and governance actions.

## 4. Core platform domains
- Identity, organization and tenant administration.
- Membership read model and source-system integration.
- Governance, circles/branches, elections and meeting resolutions.
- Dues, accounting controls, budgets, payments and audit.
- Collective agreements, clause obligations and implementation tracking.
- Legal sources, document drafting, review, approval and e-signature.
- Grievances, cases, evidence, deadlines and representation.
- Occupational health and safety reporting and follow-up.
- Communications, surveys, member participation and events.
- Analytics, dashboards and controlled reporting.
- Records archive, retention, legal hold and export.
- Integration hub and platform administration.

## 5. OT UNION first-tenant boundary
For the Oyu Tolgoi deployment:
- OT Union Hub remains the authoritative membership source.
- Management system membership access is read-only unless a separately approved, legally reviewed integration contract changes that boundary.
- Membership eligibility and the organization's 9 circles (expandable) are tenant configuration, not global product assumptions.
- No live membership, personal, financial, or case data is to be used in the preview environment.
- Never expose secrets or personal data in frontend code, Git history, logs, or public issue trackers.

## 6. Release gates
### Gate 0 — Architecture and risk baseline
Approve tenant model, data classification, threat model, role matrix, legal-source governance, and integration boundaries.

### Gate 1 — Secure foundation
Implement and test authentication, MFA, tenant isolation, authorization, audit, secrets handling, backup/restore, monitoring, and secure deployment.

### Gate 2 — First usable modules
Deliver read-only member directory integration, circle reporting, document/records workflows, legal source register, and collective agreement tracking with test data.

### Gate 3 — Operational modules
Deliver finance ledger with segregation of duties, grievance/case workflows, H&S reporting, notifications, and analytics after security and legal reviews.

### Gate 4 — Internationalization and interoperability
Add language packs, jurisdiction profiles, configurable governance, documented APIs, accessibility testing, and export/import validation.

### Gate 5 — Independent assurance
Complete legal review, privacy impact assessment where applicable, penetration testing, accessibility testing, disaster recovery exercise, ISO gap assessment, and remediation.

## 7. Non-negotiable acceptance criteria
- Tenant A cannot access Tenant B data, including through APIs, exports, search, logs, or background jobs.
- Every privileged and consequential action is attributable and auditable.
- No AI-generated legal or employment document is issued without authorized human review.
- Legal citations show source, provision, version, and effective period.
- Sensitive data is encrypted and access is least-privilege.
- Backup restoration and incident response are tested, not merely documented.
- Data export and tenant offboarding are documented and tested.
- The system is not described as ISO-certified, legally compliant, or production-ready until independent evidence supports the claim.

## 8. Immediate implementation order
1. Add tenant-aware organization configuration and permission matrix.
2. Add data classification, retention, privacy, audit, and threat-model specifications.
3. Implement secure identity and tenant authorization gates.
4. Implement legal-source and collective-agreement registries.
5. Implement controlled document workflow and evidence archive.
6. Add integration contracts and automated security tests.
7. Release only after acceptance gates pass.

## 9. Current status
This strategy establishes the target architecture and roadmap. It does not mean the existing prototype already meets these controls, is production-ready, or holds any ISO certification. Each capability must be implemented, tested, reviewed, and evidenced.
