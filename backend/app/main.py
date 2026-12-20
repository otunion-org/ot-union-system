from fastapi import FastAPI

from app.routers.members import router as members_router
from app.settings import settings

app = FastAPI(
    title=settings.app_name,
    version="0.3.0",
    description="OT UNION platform API foundation.",
)

app.include_router(members_router, prefix=settings.api_prefix)


@app.get("/health", tags=["system"])
def health_check() -> dict[str, str]:
    """Basic liveness endpoint; does not verify database or identity readiness."""
    return {"status": "ok", "environment": settings.app_env}


@app.get(f"{settings.api_prefix}/status", tags=["system"])
def api_status() -> dict[str, str]:
    return {"service": "ot-union-api", "version": "0.3.0"}
