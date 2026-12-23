# OT UNION DOCUMENT INTELLIGENCE

## Purpose
The first legal-compliance release provides a tenant-isolated legal-source register, version history, administrator-managed deterministic checks, scan findings, red/yellow/green status and recorded human review.

## Security boundary
- The rule engine runs locally in the API process. It does not call an external AI provider and does not transmit document text outside OT UNION.
- The scan endpoint accepts text explicitly supplied by an authorized caller. The client must first enforce the document's access policy.
- A document reference is checked against tenant and document access grants before a scan is stored.
- Never include confidential document text in logs, telemetry, issue reports or external AI prompts.
- Production deployment must use encrypted private object storage, encrypted backups, malware scanning, TLS, secret management and retention controls.

## Scopes
- `legal:read`: view legal sources, rules and scan reports.
- `legal:admin`: create sources, versions and rules; mark a source verified.
- `legal:scan`: run local deterministic checks.
- `legal:review`: record a human legal-review decision.
- Document-level access still applies when a scan is linked to a document.

## Rule semantics
- `required_phrase`: creates a finding when none of the configured phrases occurs in the supplied text.
- `forbidden_phrase`: creates a finding when any configured phrase occurs.
- Severity `red` means escalate for qualified legal review; `yellow` means correction/review is needed. No finding yields `green`, meaning only that no configured rule fired.
- The engine does not interpret statutes, decide legality, or certify compliance. Rules must be authored and periodically validated by qualified legal personnel against official, current sources.

## API
- `POST/GET /api/v1/legal-compliance/sources`
- `POST /api/v1/legal-compliance/sources/{source_id}/versions`
- `POST /api/v1/legal-compliance/sources/{source_id}/verify`
- `POST/GET /api/v1/legal-compliance/rules`
- `POST /api/v1/legal-compliance/scan`
- `GET /api/v1/legal-compliance/scans/{scan_id}`
- `POST /api/v1/legal-compliance/scans/{scan_id}/review`

## Important limitations
This release is not an AI legal opinion and does not automatically extract text from PDF/DOCX or retrieve live legislation. Source verification is a human-controlled flag, not an automatic official-source check. Before production, add official legal-source ingestion/version monitoring, document OCR with isolated processing, stronger review/approval gates, and security testing. A green result must never be presented as a legal guarantee.
