# Render service consolidation inventory — 2026-12-27

## Decision status

Inventory and migration preparation only. No Render service was deleted, suspended, reconfigured, redeployed, or had environment variables changed. No DNS, database, secret, or production setting was modified.

The requested end state is one public website and one operational deployment surface. The current account still has three Render services, and the safe one-service migration is not yet proven.

## Live account inventory (read-only Render API)

| Service | Render ID | Type | Root directory | Branch | Latest observed deployment |
|---|---|---|---|---|---|
| `ot-union-frontend` | `srv-dcn06e6c6qcc73bpbgug` | Static site | `frontend` | `feature/mobile-admin-web` | Live |
| `ot-union-system` | `srv-dcllgunlot8c73fmn0bg` | Web service | `backend/` | `feature/mobile-admin-web` | Live |
| `ot-union-system-1` | `srv-dcllvt40916s739n18vg` | Web service | repository root | `feature/mobile-admin-web` | Latest observed deploy failed |

All three point to the same GitHub repository and branch, but they serve different roles/configurations. Do not confuse service IDs: the static site is `srv-dcn06e6c6qcc73bpbgug`; the duplicate root web service is `srv-dcllvt40916s739n18vg`.

## Findings

### A. `ot-union-frontend` is currently the live static website

- Root directory: `frontend`.
- Publish path: `.`.
- No environment-variable keys were configured.
- Recent live deployment commit: `55d6ec071349c5bc1a7391c832e81e7314affc46`.
- The published `frontend/index.html` is the OT UNION public-facing homepage and links to `management.html`.
- Its deployment history includes multiple failed attempts on later commits, but the latest observed deployment is live.

### B. `ot-union-system` is the live FastAPI backend

- Root directory: `backend/`.
- Dockerfile path: `./Dockerfile` relative to the backend root.
- Latest observed deployment is live on commit `7b041aaeb2d0f762b513bacf7a6058fc801ead77`.
- Startup logs confirm Uvicorn started on Render's assigned port and the FastAPI application completed startup.
- Environment-variable key inventory contains `DATABASE_URL` (value intentionally not exposed).
- This service is not a duplicate of the static website: it hosts the API.

### C. `ot-union-system-1` is the likely redundant service, but deletion is blocked pending verification

- Root directory is the repository root.
- Docker runtime uses `./Dockerfile` at repository root.
- Environment-variable key inventory contains `APP_ENV` and `DATABASE_URL` (values intentionally not exposed).
- Its latest observed deployment failed. The last several deployments in the returned history also failed.
- A root-level `Dockerfile` was not found at the inspected `feature/mobile-admin-web` branch; the backend Dockerfile exists under `backend/Dockerfile`.
- It may contain a distinct database URL or environment configuration. Render's available read-only environment-variable listing exposes key names, not values, so this audit cannot prove whether its `DATABASE_URL` matches the live backend service or the managed PostgreSQL database.
- Therefore, do not delete this service until the connection target and any unique configuration are verified and preserved.

## Managed PostgreSQL observation

- Managed database: `ot-union-db`, ID `dpg-dcll1o6c6qcc73dmk46g-a`.
- Status: available; region: Singapore; plan: free.
- A read-only query of non-system tables returned an empty result (`[]`) for this database.
- This does NOT prove the production backend is using this database: the service's secret `DATABASE_URL` value was not exposed or compared. It also does not rule out data in another database.
- Do not drop, reset, migrate, or delete any database based on this observation.

## Safe consolidation path

1. Preserve the live static frontend and live FastAPI backend while the single-service target is built and tested. They are currently distinct responsibilities.
2. Verify, without displaying secrets, whether the duplicate service's `DATABASE_URL` points to the same managed database as the live backend. If not, identify and back up the distinct database before any removal.
3. Export and compare all non-secret service configuration, environment-variable names, build/runtime settings, deploy history, custom domains, and health checks. Secret values must be handled only in Render's secure interface and never committed to GitHub.
4. Prepare one combined Render web service in an isolated staging environment: serve the existing `frontend/` assets and FastAPI backend through a same-origin routing/BFF layer. Keep the current public homepage and management workspace; do not create a second site or homepage.
5. Test public routes, management workspace routes, API endpoints, session/auth, file handling, database connectivity, backups, and rollback.
6. Only after the combined service is healthy and the domain cutover is verified, retire the redundant service(s) one at a time, retaining a rollback window and configuration export.

## Current recommendation

- Keep `ot-union-frontend` and `ot-union-system` running for now.
- Treat `ot-union-system-1` as the first retirement candidate, not yet safe to delete.
- Do not delete the static site or backend merely to reach a service count of one: the one-service architecture has to be implemented and verified first.
- No deletion or service mutation is authorized by this inventory document.

## Open blockers

- Securely compare the three service's database connection targets without exposing secret values.
- Confirm custom-domain assignments for each service.
- Confirm the production database actually used by the live API and take/verify a backup.
- Implement and test the combined same-origin deployment before retiring the frontend/backend split.
