# Backend deployment — canonical main

## Render service configuration
- Repository: `https://github.com/otunion-org/ot-union-system`
- Branch: `main`
- Root directory: `backend`
- Runtime: Docker
- Dockerfile path (relative to root directory): `./Dockerfile`
- Docker context: `.`
- Health check: `/health`
- Port: Render-provided `PORT` (defaults to 8000 locally)

## Before switching the production service
1. Confirm all required environment variables from `.env.example` are present in Render. Never commit secrets.
2. Confirm the production PostgreSQL database and backup are available.
3. Review Alembic migration history against the live database; do not run destructive migrations.
4. Run backend tests and verify `/health`, `/api/v1/status`, authentication, documents, meetings, and tasks.
5. Deploy to a staging service first. Switch the production Render service only after smoke tests pass.

## Important
The currently serving Render backend may still be running the previous feature branch. Do not change its branch or database until the checks above are complete.
