from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "OT UNION API"
    app_env: str = "development"
    api_prefix: str = "/api/v1"
    database_url: str = "sqlite:///./ot_union_dev.db"
    oidc_issuer: str | None = None
    oidc_audience: str | None = None
    oidc_jwks_url: str | None = None
    # OT Union Hub credentials are supplied only through protected server environment.
    hub_api_base_url: str | None = None
    hub_api_token: str | None = None
    # Gmail OAuth is opt-in. Client secrets are injected only by server environment.
    gmail_oauth_client_id: str | None = None
    gmail_oauth_client_secret: str | None = None
    gmail_oauth_redirect_uri: str | None = None
    # Optional external AI provider configuration. Keep the key in server
    # environment/secret storage; never commit it to the repository.
    ai_api_key: str | None = None
    ai_api_base_url: str = "https://api.openai.com/v1"
    ai_model: str = "gpt-4.1-mini"
    # Private filesystem root for document bytes; never expose this path publicly.
    document_storage_root: str | None = None
    # Preview stays disabled until malware scanning and production security gates are approved.
    document_preview_enabled: bool = False
    # ClamAV is opt-in; unset host keeps the fail-closed scanner active.
    clamav_host: str | None = None
    clamav_port: int = 3310
    clamav_timeout_seconds: float = 10.0

    @field_validator("ai_api_base_url")
    @classmethod
    def validate_ai_api_base_url(cls, value: str) -> str:
        from urllib.parse import urlparse

        parsed = urlparse(value)
        if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
            raise ValueError("AI_API_BASE_URL must be an HTTPS URL without embedded credentials")
        if parsed.query or parsed.fragment:
            raise ValueError("AI_API_BASE_URL must not contain a query or fragment")
        return value.rstrip("/")

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
