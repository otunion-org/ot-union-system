# Member directory integration

## System boundary

The separate membership application is the single source of truth for:
- member enrollment and registration;
- member profile creation and edits;
- membership lifecycle and status changes;
- membership number issuance and validation.

The OT UNION management system is a leadership workspace. It must not provide member self-registration, staff enrollment, or member-profile write operations.

## Read-only capabilities in OT UNION

Authorized union leaders and elected representatives may:
- search and view member directory records;
- view membership status and organizational circle;
- view aggregate membership statistics and reports.

All access must be authenticated, tenant-scoped, role/scope-controlled, and audited. Personal data must be limited to the minimum fields needed for the user's union role.

## Integration contract to finalize with the membership application

Before enabling live data, agree and document:
1. The membership application's production API base URL and version.
2. A stable external member identifier (do not use name as a key).
3. Read-only API scopes, such as `member-directory:read` and `member-summary:read`.
4. Supported list/search/detail endpoints, pagination, filtering, and rate limits.
5. Data fields and permitted visibility by role.
6. Synchronization method: preferably authenticated server-to-server API; define webhook signing and replay protection if webhooks are used.
7. Deactivation/deletion propagation, data retention, and audit requirements.
8. Availability, timeout, retry, and stale-data behavior.

## Current implementation status

- The OT UNION `/members` API is read-only.
- Create, status-change, and circle-change endpoints are not exposed.
- The current database member rows are only a transitional read model; they are not the authoritative membership register.
- Live synchronization to the separate membership application is not configured yet. Do not enter production member data into this management system until the API contract, access controls, and synchronization have been implemented and tested.

## Security requirements

- Never expose membership application credentials to the browser.
- Store service credentials only in the backend secret manager/environment.
- Enforce least privilege and role-based access.
- Log who viewed/exported sensitive records without copying personal data into audit logs.
- Use TLS, pagination limits, rate limits, and safe error messages.


## Directory API filters and pagination

The current read-only endpoint supports bounded query parameters:

- `GET /api/v1/members?offset=0&limit=50`
- `GET /api/v1/members?q=OT-001` — partial membership-number search only.
- `GET /api/v1/members?status=active`
- `GET /api/v1/members?circle_id={uuid}`
- Filters can be combined, for example `?q=OT-001&status=active&offset=0&limit=25`.

The maximum page size is 200. Results are always restricted to the authenticated principal's tenant. Search does not inspect names, phone numbers, email addresses, or other personal information. This is intentional until the external application's approved data contract and role-specific privacy policy are available.

The endpoint returns a list for compatibility; clients should advance using `offset` and `limit`. A total-count endpoint and exports should be added only after query load, privacy, and audit requirements are specified.


## Circle-level aggregate reporting

The leadership system exposes `GET /api/v1/circles/summary` with the `circles:read` scope. It returns one aggregate row per circle: circle identity, active/inactive flag, total members, active members, and pending members. The query scopes both circles and joined member read-model rows to the authenticated tenant.

This is a reporting endpoint only. It does not register members, change membership status, or assign members to circles. Those operations remain exclusively in the separate membership application. The current counts are only as current as the synchronized read model; live OT Union Hub synchronization is not yet enabled.
