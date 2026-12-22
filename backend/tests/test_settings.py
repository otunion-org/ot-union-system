from app.settings import Settings


def test_ai_provider_configuration_has_safe_defaults():
    settings = Settings(_env_file=None)
    assert settings.ai_api_key is None
    assert settings.ai_api_base_url.startswith("https://")
    assert settings.ai_model
