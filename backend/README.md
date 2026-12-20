# Backend development

Requires Python 3.11 or newer.

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Then open `http://127.0.0.1:8000/health` or `http://127.0.0.1:8000/docs`.

## Database setup

The local default is SQLite. Install dependencies, then from the `backend` directory run:

```bash
alembic upgrade head
```

For PostgreSQL, configure `DATABASE_URL` in your private local environment. Never commit real credentials. Migration configuration reads the URL from application settings.

## Current data model

- `Tenant`: organization boundary for future multi-tenant operation.
- `Circle`: configurable union circle; number of circles is not hard-coded.
- `Member`: minimal membership identifier, status, and optional circle assignment.
- `UserAccount`: external OIDC issuer/subject reference; no passwords or tokens stored.
- `RoleAssignment`: role grant record; authorization enforcement is not implemented yet.

## Security status — not production-ready

- Authentication and authorization enforcement are not implemented.
- The role assignment table is a data model only; it does not grant or enforce permissions.
- Tenant isolation is represented in the schema but is not yet enforced by database policies or API query guards.
- Do not enter or upload real member data.
- Do not store passwords, access tokens, medical details, or sensitive personal data.
- Use a private repository before adding internal implementation details.
