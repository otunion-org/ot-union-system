from fastapi import FastAPI

from app.routers.ai import router as ai_router
from app.routers.audit import router as audit_router
from app.routers.auth import router as auth_router
from app.routers.circles import router as circles_router
from app.routers.circle_assignments import router as circle_assignments_router
from app.routers.documents import router as documents_router
from app.routers.disputes import router as disputes_router
from app.routers.governance_meetings import router as governance_meetings_router
from app.routers.governance_tasks import router as governance_tasks_router
from app.routers.engagement import router as engagement_router
from app.routers.hub_integration import router as hub_integration_router
from app.routers.members import router as members_router
from app.routers.membership_exit import router as membership_exit_router
from app.routers.role_assignments import router as role_assignments_router
from app.routers.signatures import router as signatures_router
from app.routers.safety_incidents import router as safety_incidents_router
from app.settings import settings

app = FastAPI(
    title=settings.app_name,
    version="0.8.0",
    description="OT UNION platform API foundation.",
)

app.include_router(auth_router, prefix=settings.api_prefix)
app.include_router(members_router, prefix=settings.api_prefix)
app.include_router(membership_exit_router, prefix=settings.api_prefix)
app.include_router(role_assignments_router, prefix=settings.api_prefix)
app.include_router(circles_router, prefix=settings.api_prefix)
app.include_router(circle_assignments_router, prefix=settings.api_prefix)
app.include_router(documents_router, prefix=settings.api_prefix)
app.include_router(audit_router, prefix=settings.api_prefix)
app.include_router(disputes_router, prefix=settings.api_prefix)
app.include_router(governance_meetings_router, prefix=settings.api_prefix)
app.include_router(governance_tasks_router, prefix=settings.api_prefix)
app.include_router(engagement_router, prefix=settings.api_prefix)
app.include_router(hub_integration_router, prefix=settings.api_prefix)
app.include_router(ai_router, prefix=settings.api_prefix)
app.include_router(signatures_router, prefix=settings.api_prefix)
app.include_router(safety_incidents_router, prefix=settings.api_prefix)


@app.get("/health", tags=["system"])
def health_check() -> dict[str, str]:
    """Basic liveness endpoint; does not verify database or identity readiness."""
    return {"status": "ok", "environment": settings.app_env}


@app.get(f"{settings.api_prefix}/status", tags=["system"])
def api_status() -> dict[str, str]:
    return {"service": "ot-union-api", "version": "0.8.0"}
