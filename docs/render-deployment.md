# Render deployment blueprint

This blueprint describes the OT UNION FastAPI web service only. It does not create, migrate, or expose a database and it does not configure an identity provider.

## Apply safely

1. In Render, create a Blueprint from this repository and review the proposed service before applying it.
2. Set `DATABASE_URL` in the Render service environment to the **internal** connection URL of the existing private PostgreSQL database. Never commit this value.
3. Configure `OIDC_ISSUER`, `OIDC_AUDIENCE`, and `OIDC_JWKS_URL` only after the identity provider is deployed and its issuer/JWKS endpoints are verified.
4. Deploy first to a staging service. Run migrations and verify database connectivity, authorization, tenant isolation, audit logging, backup and restore before production use.
5. The `/health` endpoint is a liveness check only. A successful response does not prove database or identity readiness.

## Important

- The Blueprint intentionally does not provision a new database, to avoid duplicate infrastructure or unexpected billing.
- The Docker image is built from the repository root using the existing root `Dockerfile`.
- The service plan is `starter`; review Render pricing and the proposed changes before applying.
- Do not load real member records or confidential union documents until the security and restore tests pass.
