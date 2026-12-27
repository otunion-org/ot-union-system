import os

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from app.database import engine

from app.routers.collective_agreements import router as collective_agreements_router
from app.routers.audit import router as audit_router
from app.routers.auth import router as auth_router
from app.routers.circles import router as circles_router
from app.routers.documents import router as documents_router
from app.routers.members import router as members_router
from app.routers.legal import router as legal_router
from app.routers.innovation import router as innovation_router
from app.routers.meetings import router as meetings_router
from app.routers.meeting_attendance import router as meeting_attendance_router
from app.routers.meeting_minutes import router as meeting_minutes_router
from app.routers.tasks import router as tasks_router
from app.routers.task_reports import router as task_reports_router
from app.settings import settings

allowed_origins = [
    origin.strip()
    for origin in os.getenv(
        "CORS_ORIGINS",
        "https://www.otunion.org,https://otunion.org,http://localhost:3000,http://127.0.0.1:5500",
    ).split(",")
    if origin.strip()
]

app = FastAPI(
    title=settings.app_name,
    version="0.4.0",
    description="OT UNION platform API foundation.",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Accept", "Authorization", "Content-Type"],
)

app.include_router(auth_router, prefix=settings.api_prefix)
app.include_router(members_router, prefix=settings.api_prefix)
app.include_router(legal_router, prefix=settings.api_prefix)
app.include_router(innovation_router, prefix=settings.api_prefix)
app.include_router(circles_router, prefix=settings.api_prefix)
app.include_router(documents_router, prefix=settings.api_prefix)
app.include_router(audit_router, prefix=settings.api_prefix)
app.include_router(collective_agreements_router, prefix=settings.api_prefix)
app.include_router(meetings_router, prefix=settings.api_prefix)
app.include_router(meeting_attendance_router, prefix=settings.api_prefix)
app.include_router(meeting_minutes_router, prefix=settings.api_prefix)
app.include_router(tasks_router, prefix=settings.api_prefix)
app.include_router(task_reports_router, prefix=settings.api_prefix)


@app.get("/health", tags=["system"])
def health_check() -> dict[str, str]:
    """Basic liveness endpoint; does not verify database or identity readiness."""
    return {"status": "ok", "environment": settings.app_env}


@app.get("/health/ready", tags=["system"])
def readiness_check() -> dict[str, str]:
    """Verify that the API can reach its configured database."""
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Database unavailable") from exc
    return {"status": "ready", "database": "ok"}


@app.get(f"{settings.api_prefix}/status", tags=["system"])
def api_status() -> dict[str, str]:
    return {"service": "ot-union-api", "version": "0.4.0"}
