from fastapi import FastAPI
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from app.database import engine
from app.routers.audit import router as audit_router
from app.routers.circles import router as circles_router
from app.routers.dashboard import router as dashboard_router
from app.routers.members import router as members_router
from app.routers.integrations import router as integrations_router
from app.routers.legal import router as legal_router
from app.routers.ai import router as ai_router
from app.routers.innovation import router as innovation_router
from app.settings import settings

app = FastAPI(
    title="OT UNION — Нэгдсэн цахим системийн API",
    version="0.4.0",
    description="OT UNION нэгдсэн цахим системийн үйлчилгээний интерфэйс. Хэрэглэгчид харагдах үндсэн хэл нь монгол хэл байна.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in settings.cors_allowed_origins.split(",") if origin.strip()],
    allow_credentials=False,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "Accept"],
)

app.include_router(members_router, prefix=settings.api_prefix)
app.include_router(circles_router, prefix=settings.api_prefix)
app.include_router(dashboard_router, prefix=settings.api_prefix)
app.include_router(audit_router, prefix=settings.api_prefix)
app.include_router(integrations_router, prefix=settings.api_prefix)
app.include_router(legal_router, prefix=settings.api_prefix)
app.include_router(ai_router, prefix=settings.api_prefix)
app.include_router(innovation_router, prefix=settings.api_prefix)


@app.get("/health", tags=["system"])
def health_check() -> dict[str, str]:
    """Basic liveness endpoint; confirms the API process is responding."""
    return {"status": "ok", "environment": settings.app_env}


@app.get("/ready", tags=["system"])
def readiness_check():
    """Verify that the configured database accepts a simple query."""
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        return {"status": "ready", "database": "connected"}
    except Exception:
        return JSONResponse(
            status_code=503,
            content={"status": "not_ready", "database": "unavailable"},
        )


@app.get(f"{settings.api_prefix}/status", tags=["system"])
def api_status() -> dict[str, object]:
    """Expose non-secret configuration readiness for deployment diagnostics."""
    oidc_ready = all((settings.oidc_issuer, settings.oidc_audience, settings.oidc_jwks_url))
    return {
        "service": "ot-union-api",
        "version": "0.4.0",
        "identity_provider_configured": bool(oidc_ready),
        "ai_provider_configured": bool(settings.ai_api_key),
        "cors_origins_configured": len([origin for origin in settings.cors_allowed_origins.split(",") if origin.strip()]),
    }
