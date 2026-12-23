from app.settings import Settings


def test_ai_provider_configuration_has_safe_defaults():
    settings = Settings(_env_file=None)
    assert settings.ai_api_key is None
    assert settings.ai_api_base_url.startswith("https://")
    assert settings.ai_model


import pytest
from pydantic import ValidationError


@pytest.mark.parametrize(
    "url",
    [
        "http://example.com/v1",
        "https://user:password@example.com/v1",
        "https://example.com/v1?token=secret",
        "https://example.com/v1#fragment",
    ],
)
def test_ai_provider_endpoint_rejects_insecure_or_credential_bearing_urls(url):
    with pytest.raises(ValidationError):
        Settings(_env_file=None, ai_api_base_url=url)


def test_ai_provider_endpoint_accepts_https_url_and_normalizes_trailing_slash():
    settings = Settings(_env_file=None, ai_api_base_url="https://api.example.com/v1/")
    assert settings.ai_api_base_url == "https://api.example.com/v1"
