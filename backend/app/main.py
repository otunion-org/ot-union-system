from fastapi import FastAPI

from app.routers.audit import router as audit_router
from app.routers.circles import router as circles_router
from app.routers.dashboard import router as dashboard_router
from app.routers.members import router as members_router
from app.routers.integrations import router as integrations_router
from app.routers.legal import router as legal_router
from app.routers.ai import router as ai_router\nfrom app.routers.innovation import router as innovation_router
from app.settings import settings

app = FastAPI(
    title="OT UNION — Нэгдсэн цахим системийн API",
    version="0.4.0",
    description="OT UNION нэгдсэн цахим системийн үйлчилгээний интерфэйс. Хэрэглэгчид харагдах үндсэн хэл нь монгол хэл байна.",
)

app.include_router(members_router, prefix=settings.api_prefix)
app.include_router(circles_router, prefix=settings.api_prefix)
app.include_router(dashboard_router, prefix=settings.api_prefix)
app.include_router(audit_router, prefix=settings.api_prefix)
app.include_router(integrations_router, prefix=settings.api_prefix)
app.include_router(legal_router, prefix=settings.api_prefix)
app.include_router(ai_router, prefix=settings.api_prefix)\napp.include_router(innovation_router, prefix=settings.api_prefix)


@app.get("/health", tags=["system"])
def health_check() -> dict[str, str]:
    """Basic liveness endpoint; does not verify database or identity readiness."""
    return {"status": "ok", "environment": settings.app_env}


@app.get(f"{settings.api_prefix}/status", tags=["system"])
def api_status() -> dict[str, str]:
    return {"service": "ot-union-api", "version": "0.4.0"}
