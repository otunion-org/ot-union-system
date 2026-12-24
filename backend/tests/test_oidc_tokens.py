from datetime import datetime, timedelta, timezone
import uuid

import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials

from app import security


@pytest.fixture()
def oidc(monkeypatch):
    private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    monkeypatch.setattr(security.settings, "oidc_issuer", "https://identity.example.test/")
    monkeypatch.setattr(security.settings, "oidc_audience", "ot-union-api")
    monkeypatch.setattr(security.settings, "oidc_jwks_url", "https://identity.example.test/jwks")
    monkeypatch.setattr(security, "_jwks_client", lambda: FakeJwks(private_key.public_key()))
    return private_key


class FakeSigningKey:
    def __init__(self, key):
        self.key = key


class FakeJwks:
    def __init__(self, key):
        self.key = key

    def get_signing_key_from_jwt(self, token):
        return FakeSigningKey(self.key)


def make_token(private_key, **overrides):
    now = datetime.now(timezone.utc)
    claims = {
        "iss": "https://identity.example.test/",
        "aud": "ot-union-api",
        "sub": "member-123",
        "tenant_id": str(uuid.UUID("00000000-0000-0000-0000-000000000001")),
        "scope": "documents:read documents:write",
        "iat": now,
        "exp": now + timedelta(minutes=5),
    }
    claims.update(overrides)
    return jwt.encode(claims, private_key, algorithm="RS256")


def credentials(token):
    return HTTPAuthorizationCredentials(scheme="Bearer", credentials=token)


def test_valid_oidc_token_builds_principal(oidc):
    principal = security.get_current_principal(credentials(make_token(oidc)))

    assert principal.subject == "member-123"
    assert principal.tenant_id == "00000000-0000-0000-0000-000000000001"
    assert principal.scopes == frozenset({"documents:read", "documents:write"})


@pytest.mark.parametrize(
    "claims",
    [
        {"iss": "https://attacker.example.test/"},
        {"aud": "another-api"},
        {"tenant_id": "not-a-uuid"},
        {"sub": ""},
        {"scope": ["documents:write"]},
    ],
)
def test_invalid_oidc_claims_are_rejected(oidc, claims):
    with pytest.raises(HTTPException) as error:
        security.get_current_principal(credentials(make_token(oidc, **claims)))

    assert error.value.status_code == 401


def test_expired_oidc_token_is_rejected(oidc):
    expired = datetime.now(timezone.utc) - timedelta(minutes=5)
    token = make_token(oidc, iat=expired - timedelta(minutes=5), exp=expired)

    with pytest.raises(HTTPException) as error:
        security.get_current_principal(credentials(token))

    assert error.value.status_code == 401
