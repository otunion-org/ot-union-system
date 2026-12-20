from fastapi import FastAPI
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "OT UNION API"
    app_env: str = "development"
    api_prefix: str = "/api/v1"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()

app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description="Initial OT UNION API foundation.",
)


@app.get("/health", tags=["system"])
def health_check() -> dict[str, str]:
    """Basic liveness endpoint; not a production readiness check."""
    return {"status": "ok", "environment": settings.app_env}


@app.get(f"{settings.api_prefix}/status", tags=["system"])
def api_status() -> dict[str, str]:
    return {"service": "ot-union-api", "version": "0.1.0"}
