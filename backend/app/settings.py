from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "OT UNION API"
    app_env: str = "development"
    api_prefix: str = "/api/v1"
    database_url: str = "sqlite:///./ot_union_dev.db"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
