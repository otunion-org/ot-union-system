from types import SimpleNamespace

from app.routers import integrations
from app.security import Principal


def test_status_endpoint_returns_only_safe_readiness_metadata(monkeypatch):
    monkeypatch.setattr(
        integrations,
        "settings",
        SimpleNamespace(
            ot_union_hub_api_base_url="https://hub.example/api",
            ot_union_hub_read_token="private-service-token",
            ot_union_hub_timeout_seconds=8.0,
        ),
    )
    principal = Principal(
        subject="union-leader",
        tenant_id="00000000-0000-0000-0000-000000000001",
        scopes=frozenset({"integrations:read"}),
    )

    result = integrations.ot_union_hub_status(principal)

    assert result == {
        "provider": "ot_union_hub",
        "configured": True,
        "mode": "read_only",
        "live_sync_enabled": False,
    }
    assert "private-service-token" not in str(result)
    assert "hub.example" not in str(result)
