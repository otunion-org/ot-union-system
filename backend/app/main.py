from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text

from app.database import engine
from app.routers.audit import router as audit_router
from app.routers.auth import router as auth_router
from app.routers.circles import router as circles_router
from app.routers.dashboard import router as dashboard_router
from app.routers.documents import router as documents_router
from app.routers.integrations import router as integrations_router
from app.routers.legal import router as legal_router
from app.routers.ai import router as ai_router
from app.routers.innovation import router as innovation_router
from app.routers.members import router as members_router
from app.routers.collective_agreements import router as collective_agreements_router
from app.routers.meetings import router as meetings_router
from app.routers.meeting_attendance import router as meeting_attendance_router
from app.routers.meeting_minutes import router as meeting_minutes_router
from app.routers.tasks import router as tasks_router
from app.routers.task_reports import router as task_reports_router
from app.settings import settings

app = FastAPI(
    title="OT UNION — Нэгдсэн цахим системийн API",
    version="0.5.0",
    description="OT UNION нэгдсэн цахим системийн нэгтгэсэн API.",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in settings.cors_allowed_origins.split(",") if origin.strip()],
    allow_credentials=False,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Accept", "Authorization", "Content-Type"],
)

# Existing Render modules remain registered; core modules are added to the same API.
for router in (
    auth_router, members_router, circles_router, dashboard_router, audit_router,
    integrations_router, legal_router, ai_router, innovation_router,
    documents_router, collective_agreements_router, meetings_router,
    meeting_attendance_router, meeting_minutes_router, tasks_router, task_reports_router,
):
    app.include_router(router, prefix=settings.api_prefix)


@app.get("/health", tags=["system"])
def health_check() -> dict[str, str]:
    return {"status": "ok", "environment": settings.app_env}


@app.get("/ready", tags=["system"])
@app.get("/health/ready", tags=["system"])
def readiness_check():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        return {"status": "ready", "database": "connected"}
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Database unavailable") from exc


@app.get(f"{settings.api_prefix}/status", tags=["system"])
def api_status() -> dict[str, object]:
    oidc_ready = all((settings.oidc_issuer, settings.oidc_audience, settings.oidc_jwks_url))
    return {
        "service": "ot-union-api",
        "version": "0.5.0",
        "identity_provider_configured": bool(oidc_ready),
        "ai_provider_configured": bool(settings.ai_api_key),
        "ot_union_hub_configured": bool(settings.ot_union_hub_api_base_url and settings.ot_union_hub_read_token),
        "cors_origins_configured": len([o for o in settings.cors_allowed_origins.split(",") if o.strip()]),
    }
