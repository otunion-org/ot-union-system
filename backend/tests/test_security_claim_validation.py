import pytest
from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials

from app import security


class FakeSigningKey:
    key = "test-public-key"


class FakeJwksClient:
    def get_signing_key_from_jwt(self, token):
        assert token == "signed-test-token"
        return FakeSigningKey()


def configured_oidc(monkeypatch, claims):
    monkeypatch.setattr(security.settings, "oidc_issuer", "https://identity.example")
    monkeypatch.setattr(security.settings, "oidc_audience", "ot-union-api")
    monkeypatch.setattr(security.settings, "oidc_jwks_url", "https://identity.example/jwks")
    monkeypatch.setattr(security, "_jwks_client", lambda: FakeJwksClient())
    monkeypatch.setattr(security.jwt, "decode", lambda *args, **kwargs: claims)


def bearer_credentials():
    return HTTPAuthorizationCredentials(
        scheme="Bearer",
        credentials="signed-test-token",
    )


def valid_claims(**overrides):
    claims = {
        "sub": "user-123",
        "tenant_id": "00000000-0000-0000-0000-000000000001",
        "scope": "documents:read meetings:read",
    }
    claims.update(overrides)
    return claims


def test_valid_claims_are_normalized_into_principal(monkeypatch):
    configured_oidc(monkeypatch, valid_claims())

    principal = security.get_current_principal(credentials=bearer_credentials())

    assert principal.subject == "user-123"
    assert principal.tenant_id == "00000000-0000-0000-0000-000000000001"
    assert principal.scopes == frozenset({"documents:read", "meetings:read"})


@pytest.mark.parametrize(
    "claims",
    [
        valid_claims(sub=""),
        valid_claims(sub=123),
        valid_claims(tenant_id="not-a-uuid"),
        valid_claims(tenant_id=""),
        valid_claims(scope=["documents:read"]),
    ],
)
def test_malformed_identity_claims_are_rejected(monkeypatch, claims):
    configured_oidc(monkeypatch, claims)

    with pytest.raises(HTTPException) as error:
        security.get_current_principal(credentials=bearer_credentials())

    assert error.value.status_code == 401
    assert error.value.detail == "Invalid access token"


def test_missing_scope_defaults_to_no_permissions(monkeypatch):
    claims = valid_claims()
    claims.pop("scope")
    configured_oidc(monkeypatch, claims)

    principal = security.get_current_principal(credentials=bearer_credentials())

    assert principal.scopes == frozenset()
