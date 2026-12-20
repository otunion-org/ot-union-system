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
Initial source foundation only. Not deployed. No real member data or production authentication is configured.
