# OT UNION API — production deployment scaffold

This deployment runs the FastAPI service and PostgreSQL with persistent Docker volumes.
It is a server deployment scaffold, not a live deployment. It does not provision DNS,
TLS, an OIDC tenant, malware scanning, backups, or a hosting account.

## Required before startup

1. Provision a Linux host with Docker Engine and Compose.
2. Copy `.env.production.example` to `.env`; set strong unique PostgreSQL credentials.
3. Configure a real OIDC provider. Its access tokens must contain:
   - `iss`, `aud`, `sub`, `exp`, `iat`
   - a UUID `tenant_id` claim
   - scopes: `documents:read`, `documents:write`, `documents:assign`,
     `documents:attachments:read`, `documents:attachments:write`
   - RS256 signing keys available at `OIDC_JWKS_URL`.
4. Configure TLS termination and a reverse proxy in front of localhost port 8000.
   Do not expose PostgreSQL publicly. Restrict API ingress to the trusted proxy.
5. Establish encrypted off-host backups and test restore before accepting operational data.

## Start

From the repository root:

```sh
cp .env.production.example .env
# Edit .env with real credentials and OIDC values.
docker compose -f docker-compose.production.yml build
docker compose -f docker-compose.production.yml run --rm api alembic upgrade head
docker compose -f docker-compose.production.yml up -d
docker compose -f docker-compose.production.yml ps
curl -fsS http://127.0.0.1:8000/health/live
```

The API exposes a liveness check at `/health/live`. The API binds only to 127.0.0.1. A reverse proxy must provide HTTPS and forward
requests to that local port. The public GitHub Pages website is a static site and
cannot host this API process or PostgreSQL database.

## Mandatory security gates

- Do not set `DOCUMENT_STORAGE_ROOT` in the production environment until an
  antivirus/malware scanning adapter is integrated, tested, and configured to fail
  closed. The named volume exists but the API's upload/download endpoints remain
  unavailable while the setting is absent.
- The current PDF signature and size checks are not malware scanning.
- Configure MFA and enforce role/scope assignment in the identity provider.
- Configure encryption at rest for host disks and backups, retention, monitoring,
  alerting, and a tested disaster-recovery procedure.
- Run a security review, dependency scanning, and tenant-isolation tests before
  production use.
- Never store real member data or confidential union/company documents in a public
  repository, GitHub Pages, demo localStorage, or an unverified host.

## Current limitations

- No hosting provider or server credentials are connected from this repository.
- No OIDC provider has been provisioned or verified.
- No TLS reverse proxy, malware scanner, backup target, or production monitoring
  has been provisioned.
- The web document-register page is still a browser-local prototype; this scaffold
  does not silently turn it into a multi-user system.
