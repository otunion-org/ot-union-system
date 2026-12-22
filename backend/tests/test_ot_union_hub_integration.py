from app.integrations.ot_union_hub import OTUnionHubConfig


def test_integration_is_disabled_without_credentials():
    config = OTUnionHubConfig(api_base_url=None, read_token=None)
    assert config.is_configured is False
    assert config.readiness()["live_sync_enabled"] is False


def test_integration_requires_https_and_read_token():
    assert not OTUnionHubConfig("http://hub.example", "token").is_configured
    assert not OTUnionHubConfig("https://hub.example", None).is_configured
    assert OTUnionHubConfig("https://hub.example", "read-only-token").is_configured


def test_readiness_never_exposes_token():
    config = OTUnionHubConfig("https://hub.example", "secret-token")
    status = config.readiness()
    assert "secret-token" not in str(status)
    assert status["mode"] == "read_only"
