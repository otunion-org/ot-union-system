# Gmail OAuth authorization foundation

## What is implemented
- Opt-in server settings for Google OAuth client ID, client secret and HTTPS redirect URI.
- Authorization URL builder for each explicitly registered mailbox.
- High-entropy OAuth state and nonce values.
- PKCE S256 verifier/challenge.
- Least-privilege Gmail `gmail.readonly` scope only.
- Login hint binds the Google consent screen to the selected mailbox address.

## Mandatory server-side callback requirements (not implemented by this foundation)
1. Store state, nonce, PKCE verifier, authenticated actor, tenant and expected mailbox in a protected server-side one-time record with a short expiry.
2. Consume state exactly once; reject missing, expired, replayed, mismatched or cross-tenant state.
3. Exchange authorization code only from the backend over HTTPS; never expose client secret or tokens to browser code.
4. Validate Google's ID token signature, issuer, audience, expiry, nonce and verified email identity. Require the returned email to exactly match the mailbox being connected.
5. Encrypt refresh/access tokens using a managed secret/KMS facility; store only an encrypted secret reference in the application database. Never log tokens or authorization codes.
6. Support per-mailbox disconnect/revocation and audit every connect, refresh, failure and revoke event.
7. Apply CSRF protection, rate limits, strict redirect URI allowlist and secure cookie/session policy.

## Operational status
This is not a live connection. No client ID, client secret, callback endpoint, token exchange, token storage or Gmail API access is configured. All three mailboxes remain pending authorization until each owner completes a separate Google consent flow and identity verification.
