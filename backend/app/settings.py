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
    # OT Union Hub integration is disabled until Alpha Fox supplies an API contract.
    ot_union_hub_api_base_url: str | None = None
    ot_union_hub_read_token: str | None = None
    ot_union_hub_timeout_seconds: float = 10.0
    ai_api_key: str | None = None
    ai_model: str = "gpt-4.1-mini"
    ai_base_url: str | None = None

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    def normalized_database_url(self) -> str:
        """Normalize Render's PostgreSQL URL for the installed psycopg 3 driver."""
        url = self.database_url
        if url.startswith("postgres://"):
            return "postgresql+psycopg://" + url.removeprefix("postgres://")
        if url.startswith("postgresql://"):
            return "postgresql+psycopg://" + url.removeprefix("postgresql://")
        return url


settings = Settings()
