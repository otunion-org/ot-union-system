import pytest
from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials

from app import security
from app.security import Principal, get_current_principal, require_scope


def test_protected_access_fails_closed_without_identity_provider(monkeypatch):
    monkeypatch.setattr(security.settings, "oidc_issuer", None)
    monkeypatch.setattr(security.settings, "oidc_audience", None)
    monkeypatch.setattr(security.settings, "oidc_jwks_url", None)
    with pytest.raises(HTTPException) as exc:
        get_current_principal(credentials=None)
    assert exc.value.status_code == 503


def test_protected_access_requires_bearer_token_when_identity_provider_configured(monkeypatch):
    monkeypatch.setattr(security.settings, "oidc_issuer", "https://identity.example")
    monkeypatch.setattr(security.settings, "oidc_audience", "ot-union-api")
    monkeypatch.setattr(security.settings, "oidc_jwks_url", "https://identity.example/.well-known/jwks.json")
    with pytest.raises(HTTPException) as exc:
        get_current_principal(credentials=None)
    assert exc.value.status_code == 401


def test_scope_dependency_rejects_missing_permission():
    dependency = require_scope("members:write")
    principal = Principal(
        subject="test-subject",
        tenant_id="00000000-0000-0000-0000-000000000001",
        scopes=frozenset({"members:read"}),
    )
    with pytest.raises(HTTPException) as exc:
        dependency(principal=principal)
    assert exc.value.status_code == 403


def test_scope_dependency_accepts_required_permission():
    dependency = require_scope("members:read")
    principal = Principal(
        subject="test-subject",
        tenant_id="00000000-0000-0000-0000-000000000001",
        scopes=frozenset({"members:read"}),
    )
    assert dependency(principal=principal) == principal


def test_oversized_bearer_token_is_rejected_before_jwks_lookup(monkeypatch):
    monkeypatch.setattr(security.settings, "oidc_issuer", "https://identity.example")
    monkeypatch.setattr(security.settings, "oidc_audience", "ot-union-api")
    monkeypatch.setattr(security.settings, "oidc_jwks_url", "https://identity.example/.well-known/jwks.json")
    def fail_if_called():
        raise AssertionError("JWKS lookup must not run for oversized tokens")
    monkeypatch.setattr(security, "_jwks_client", fail_if_called)
    credentials = HTTPAuthorizationCredentials(scheme="Bearer", credentials="x" * 16_385)
    with pytest.raises(HTTPException) as exc:
        get_current_principal(credentials=credentials)
    assert exc.value.status_code == 401


def test_invalid_scope_name_is_rejected():
    with pytest.raises(ValueError):
        require_scope("members:read admin")


def test_auth_router_is_registered_and_protected():
    from app.main import app
    route = next(route for route in app.routes if getattr(route, "path", None) == "/api/v1/auth/me")
    assert "GET" in route.methods
    assert route.dependant.dependencies
