import uuid

import pytest
from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials

from app import security
from app.security import Principal, _ensure_active_account, get_current_principal, require_scope


def test_protected_access_fails_closed_without_identity_provider(monkeypatch):
    monkeypatch.setattr(security.settings, "oidc_issuer", None)
    monkeypatch.setattr(security.settings, "oidc_audience", None)
    monkeypatch.setattr(security.settings, "oidc_jwks_url", None)
    with pytest.raises(HTTPException) as exc:
        get_current_principal(credentials=None, db=None)
    assert exc.value.status_code == 503


def test_protected_access_requires_bearer_token_when_identity_provider_configured(monkeypatch):
    monkeypatch.setattr(security.settings, "oidc_issuer", "https://identity.example")
    monkeypatch.setattr(security.settings, "oidc_audience", "ot-union-api")
    monkeypatch.setattr(security.settings, "oidc_jwks_url", "https://identity.example/.well-known/jwks.json")
    with pytest.raises(HTTPException) as exc:
        get_current_principal(credentials=None, db=None)
    assert exc.value.status_code == 401


def test_scope_dependency_rejects_missing_permission():
    dependency = require_scope("members:write")
    principal = Principal("test-subject", "00000000-0000-0000-0000-000000000001", frozenset({"members:read"}))
    with pytest.raises(HTTPException) as exc:
        dependency(principal=principal)
    assert exc.value.status_code == 403


def test_scope_dependency_accepts_required_permission():
    dependency = require_scope("members:read")
    principal = Principal("test-subject", "00000000-0000-0000-0000-000000000001", frozenset({"members:read"}))
    assert dependency(principal=principal) == principal


def test_oversized_bearer_token_is_rejected_before_jwks_lookup(monkeypatch):
    monkeypatch.setattr(security.settings, "oidc_issuer", "https://identity.example")
    monkeypatch.setattr(security.settings, "oidc_audience", "ot-union-api")
    monkeypatch.setattr(security.settings, "oidc_jwks_url", "https://identity.example/.well-known/jwks.json")
    monkeypatch.setattr(security, "_jwks_client", lambda: (_ for _ in ()).throw(AssertionError("JWKS lookup called")))
    credentials = HTTPAuthorizationCredentials(scheme="Bearer", credentials="x" * 16_385)
    with pytest.raises(HTTPException) as exc:
        get_current_principal(credentials=credentials, db=None)
    assert exc.value.status_code == 401


class FakeDB:
    def __init__(self, values):
        self.values = iter(values)

    def scalar(self, statement):
        return next(self.values)


def test_inactive_tenant_is_denied():
    tenant = type("TenantStub", (), {"is_active": False})()
    with pytest.raises(HTTPException) as exc:
        _ensure_active_account(FakeDB([tenant]), "issuer", "subject", uuid.uuid4())
    assert exc.value.status_code == 403


def test_unprovisioned_user_is_denied():
    tenant = type("TenantStub", (), {"is_active": True})()
    with pytest.raises(HTTPException) as exc:
        _ensure_active_account(FakeDB([tenant, None]), "issuer", "subject", uuid.uuid4())
    assert exc.value.status_code == 403


def test_inactive_user_is_denied():
    tenant = type("TenantStub", (), {"is_active": True})()
    account = type("AccountStub", (), {"is_active": False})()
    with pytest.raises(HTTPException) as exc:
        _ensure_active_account(FakeDB([tenant, account]), "issuer", "subject", uuid.uuid4())
    assert exc.value.status_code == 403


def test_invalid_scope_name_is_rejected():
    with pytest.raises(ValueError):
        require_scope("members:read admin")


def test_auth_router_is_registered_and_protected():
    from app.main import app

    # Inspect the generated API schema rather than FastAPI's internal route
    # wrappers, which may differ across supported FastAPI versions.
    operation = app.openapi()["paths"]["/api/v1/auth/me"]["get"]
    assert operation["operationId"] == "current_identity_api_v1_auth_me_get"
    assert operation["security"] == [{"HTTPBearer": []}]
