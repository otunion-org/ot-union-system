from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "OT UNION API"
    app_env: str = "development"
    api_prefix: str = "/api/v1"
    cors_allowed_origins: str = "https://www.otunion.org,https://otunion.org,https://ot-union-frontend.onrender.com,https://ot-union-web.vercel.app"
    database_url: str = "sqlite:///./ot_union_dev.db"
    oidc_issuer: str | None = None
    oidc_audience: str | None = None
    oidc_jwks_url: str | None = None

    # Existing optional OT UNION Hub and AI integrations.
    ot_union_hub_api_base_url: str | None = None
    ot_union_hub_read_token: str | None = None
    ot_union_hub_timeout_seconds: float = 10.0
    ai_api_key: str | None = None
    ai_model: str = "gpt-4.1-mini"
    ai_base_url: str | None = None

    # Private document storage and malware scanning settings.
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

    def normalized_database_url(self) -> str:
        url = self.database_url
        if url.startswith("postgres://"):
            return "postgresql+psycopg://" + url.removeprefix("postgres://")
        if url.startswith("postgresql://"):
            return "postgresql+psycopg://" + url.removeprefix("postgresql://")
        return url


settings = Settings()
