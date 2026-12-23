# OT Union Hub integration plan

## Decision

The existing OT Union Hub membership app remains the system of record for member registration, membership identity, membership status, and QR credentials. The Management Portal must not create a second member registry or collect duplicate member profiles.

The Management Portal focuses on:
1. Document management
2. Meetings and decisions
3. Cooperation and partner relations
4. Work reports
5. Work plans and task follow-up

## Integration boundary

- OT Union Hub is the authoritative source for member records and QR credentials.
- The Management Portal may consume only the minimum information needed for authorized workflows.
- Initial integration should be read-only. Do not write to the membership app until its owner-approved API contract and reconciliation rules are documented.
- Prefer stable opaque member IDs and aggregate counts. Do not copy names, personal numbers, phone numbers, payroll, medical, or other sensitive fields into the Management Portal unless a documented use case and explicit authorization require them.
- Do not scrape the app, reuse a user session, or store app passwords/tokens in source code.
- If the membership app has no supported API, keep the systems separate and use an approved export/import or a future API gateway rather than attempting an unsafe direct connection.

## Required information before live connection

The integration cannot be activated until the app owner supplies:
- Official API base URL and API documentation (OpenAPI/Swagger preferred), or the app's source repository and deployment details.
- Authentication method (OAuth2/OIDC service account or signed service-to-service credentials), scopes, and token rotation process.
- Approved fields and operations (read-only minimum for phase 1).
- Stable member identifier and mapping rules for the existing nine circles.
- Rate limits, pagination, error responses, audit requirements, and data retention rules.
- A non-production test environment and synthetic test account.

Never send passwords, private keys, access tokens, or production member exports in chat or commit them to this public repository. Configure credentials only in a protected server-side secret store after security review.

## Proposed first endpoints (subject to the app's actual API)

The following are target capabilities, not claims that these endpoints already exist:
- Fetch minimal membership status by opaque member ID for access checks.
- Fetch aggregate membership counts by circle and status for dashboards.
- Validate a member QR credential without exposing the QR secret or unnecessary profile fields.

The Management Portal must not issue, modify, or revoke membership credentials.

## Failure and privacy behaviour

- If OT Union Hub is unavailable, the Management Portal must show integration status as unavailable and must not silently create substitute member records.
- Cache only approved aggregate or minimal fields, with a documented expiry.
- Log integration access metadata (actor, time, action, outcome) without logging secrets or unnecessary personal data.
- Apply role-based authorization in both systems; a successful login to one app does not automatically grant access to the other.
- Use HTTPS and verify the remote service identity. Fail closed on invalid or expired credentials.

## Implementation phases

1. Confirm the existing app's API and owner-approved data contract.
2. Build a server-side connector and mock contract tests using synthetic data.
3. Add read-only aggregate/member-reference integration.
4. Complete privacy, security, and access review.
5. Enable production connection only after approval by the authorized union representatives and app owner.
