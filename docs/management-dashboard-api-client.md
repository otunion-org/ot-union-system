# Management dashboard API client

File: `web/assets/management-api.js`

## What it does
- Calls the current FastAPI document dashboard endpoints using same-origin relative URLs.
- Calls `GET /api/v1/auth/me` first and checks for `documents:read` before requesting document metrics.
- Loads the summary and due-items widgets concurrently.
- Converts 401, 403, 503, network, and malformed-response conditions into explicit Mongolian UI errors.
- Never inserts demo metrics or stores bearer tokens in browser storage.

## Integration prerequisites
1. Merge the authenticated identity endpoint PR so `GET /api/v1/auth/me` exists on the deployed API.
2. Configure the identity provider and verify issuer, audience, JWKS URL, tenant UUID claim, and space-delimited scope claim.
3. Put a same-origin backend-for-frontend (BFF) or reverse proxy in front of the portal and API. The BFF must maintain a Secure, HttpOnly, SameSite session and attach/refresh the access token server-side.
4. Serve the portal and expose the API at the same origin under `/api/v1`. Do not add a token to JavaScript, localStorage, query strings, or static configuration.
5. Load this module from the portal only after the BFF/session is available. Render a clear signed-out, forbidden, or service-not-ready state for errors; do not fall back to the existing preview numbers.

## Example
```js
import { loadDocumentDashboard, PortalApiError } from "./assets/management-api.js";

try {
  const { identity, summary, dueItems } = await loadDocumentDashboard();
  // Render only the values returned by the authenticated API.
} catch (error) {
  if (error instanceof PortalApiError) {
    // Use error.code to render signed-out / forbidden / not-ready / retry UI.
  }
}
```

## Current limitations
This is a client-side API adapter, not an authentication implementation. It does not perform OIDC redirects, hold credentials, implement the BFF, or connect the preview page by itself. The existing portal preview remains a DEMO until those prerequisites are complete. The identity endpoint is proposed in PR #34 and is not assumed to be merged.
