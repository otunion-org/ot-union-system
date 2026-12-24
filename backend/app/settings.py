from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "OT UNION API"
    app_env: str = "development"
    api_prefix: str = "/api/v1"
    database_url: str = "sqlite:///./ot_union_dev.db"
    oidc_issuer: str | None = None
    oidc_audience: str | None = None
    oidc_jwks_url: str | None = None
    document_storage_backend: str = "disabled"
    document_storage_root: str = "/var/lib/ot-union/private-documents"
    document_storage_max_bytes: int = 20 * 1024 * 1024
    document_storage_bucket: str | None = None
    document_storage_region: str | None = None
    document_storage_endpoint_url: str | None = None
    clamav_host: str | None = None
    clamav_port: int = 3310
    clamav_timeout_seconds: int = 30
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
