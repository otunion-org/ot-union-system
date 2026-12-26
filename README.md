# OT UNION Platform

**One Union. One Voice. Stronger Together.**

Digital platform for the **Оюу толгойн орон нутгийн ажилчдын үйлдвэрчний эвлэлийн хороо**.

## Product areas
- Member Hub
- Management Portal
- AI HUB (human-reviewed assistance)
- Media and communications
- Learning and safety resources

## Initial technical direction
- API: Python + FastAPI
- Database: PostgreSQL for production; SQLite only for local development
- Web: responsive, mobile-first application
- Identity: OIDC + MFA before any member data is handled
- Operations: audit logging, backups, monitoring, and access reviews

## Security rules
1. This repository is public. Everything committed here is public.
2. Never commit passwords, API keys, tokens, personal or medical data, or real member records.
3. This starter is not production-ready and must not be used with real member data.
4. Enforce authentication, role-based access, and tenant isolation before protected features.
5. AI is advisory only; authorized people make all legal, employment, membership, financial, voting, and strike decisions.

## Local backend
See [backend/README.md](backend/README.md).

## Current status
- Canonical public site: https://www.otunion.org/
- Production static deployment source: `web/` on `main`.
- The public homepage and management workspace are integrated into one page; `management.html` is a compatibility redirect.
- The `frontend/` tree is a mirror checked by GitHub Actions, not a separate public site.
- Deployment and mirror checks succeeded for commit `44fb10ff201813473157d5607cc1c8106d5dc2af` on 2026-12-26.
- Management modules and backend capabilities still require module-by-module authentication, authorization, data, and production-readiness validation. Do not use real confidential member data until those controls are verified.

See [Single-platform site audit](docs/SINGLE_PLATFORM_SITE_AUDIT_2026-12-26.md) for the inventory of old preview pages and integration branches.
