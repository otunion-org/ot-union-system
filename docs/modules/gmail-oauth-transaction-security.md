# Gmail OAuth transaction persistence

Migration `0022_mailbox_oauth_state` adds a short-lived, single-use transaction record bound to the authenticated actor, tenant and registered mailbox.

- Persist only a SHA-256 hash of OAuth `state` and `nonce`.
- Persist the PKCE verifier only in an approved external secret manager; the database stores an opaque `pkce_verifier_secret_ref`.
- `expires_at` and `consumed_at` support expiry and one-time use.
- The composite mailbox foreign key prevents cross-tenant transaction binding.

The API must atomically claim a state record (conditional update where `consumed_at IS NULL AND expires_at > now`) before exchanging an authorization code. It must verify the Google ID token signature, issuer, audience, expiry, nonce and exact mailbox email. Callback must reject missing, expired, reused, mismatched or provider-error states.

This schema alone does not enable OAuth callback, token exchange, secret-manager integration, Gmail access or mailbox connection. Those remain blocked until the deployment's secret manager and Google token verification dependencies are configured and security-tested.
