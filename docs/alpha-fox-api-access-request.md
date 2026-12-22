# OT Union Hub – API access request for Alpha Fox Solution LLC

**Purpose:** connect the OT UNION management system to the existing OT Union Hub membership application. OT Union Hub remains the sole source of truth for member registration and profile changes. The management system needs a strictly read-only directory/reporting feed.

## Requested technical deliverables

1. Current API/OpenAPI (Swagger) specification and production API base URL.
2. A separate server-to-server service account or credential with read-only scopes only. No administrator login, shared human password, or write permission is requested.
3. A paginated member-list endpoint and, if supported, member-detail endpoint. Please identify supported filters and maximum page size.
4. Stable immutable member ID and the exact field definitions, types, nullability, and permitted use. Proposed minimum fields: external member ID, membership number, full name, membership status, circle, department, SAP/employee identifier if approved, join date, and last-updated timestamp. Please identify which fields can be withheld or masked.
5. Incremental synchronization support (`updated_since` cursor or equivalent), or signed webhooks with timestamp, signature verification, replay protection, and retry guidance.
6. Documented behavior for approved, pending, suspended, resigned, and deleted/deactivated memberships.
7. Rate limits, timeout guidance, error codes, availability expectations, token expiry/rotation, and test/sandbox environment.
8. Written confirmation that the integration credential can only read the agreed member-directory fields and cannot create, edit, approve, suspend, or delete members.

## Security and governance requirements

- All traffic must use HTTPS/TLS.
- Credentials will be stored only in the OT UNION backend secret store/environment and never in frontend code, browser storage, GitHub source, or chat.
- Access will be limited by OT UNION roles/scopes and logged for audit.
- The management system will not become a second member register and will not write data back to OT Union Hub.
- Please confirm the data-processing, retention, and incident-notification arrangements before production sync.

## Current status

This is a technical request checklist, not an assertion that an API exists or that synchronization is active. Live sync remains disabled until the API contract and read-only credential are provided, reviewed, and tested.
