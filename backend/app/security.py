from dataclasses import dataclass
from functools import lru_cache
from typing import Any
import uuid

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt import PyJWKClient, PyJWTError

from app.settings import settings

bearer = HTTPBearer(auto_error=False)


@dataclass(frozen=True)
class Principal:
    subject: str
    tenant_id: str
    scopes: frozenset[str]


@lru_cache(maxsize=1)
def _jwks_client() -> PyJWKClient:
    if not settings.oidc_jwks_url:
        raise RuntimeError("OIDC_JWKS_URL is not configured")
    return PyJWKClient(settings.oidc_jwks_url, cache_keys=True)


def get_current_principal(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
) -> Principal:
    """Validate an OIDC access token; reject all protected access if IdP is unset."""
    if not settings.oidc_issuer or not settings.oidc_audience or not settings.oidc_jwks_url:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Identity provider is not configured",
        )
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(status_code=401, detail="Bearer token required")

    if len(credentials.credentials) > 16_384:
        raise HTTPException(status_code=401, detail="Invalid access token")

    try:
        signing_key = _jwks_client().get_signing_key_from_jwt(credentials.credentials)
        claims: dict[str, Any] = jwt.decode(
            credentials.credentials,
            signing_key.key,
            algorithms=["RS256"],
            issuer=settings.oidc_issuer,
            audience=settings.oidc_audience,
            options={"require": ["exp", "iat", "iss", "aud", "sub"]},
        )
        subject = claims.get("sub")
        tenant_id = claims.get("tenant_id")
        raw_scopes = claims.get("scope", "")
        if not isinstance(subject, str) or not subject:
            raise ValueError("Missing subject")
        if not isinstance(tenant_id, str) or not tenant_id:
            raise ValueError("Missing tenant_id")
        tenant_id = str(uuid.UUID(tenant_id))
        scopes = frozenset(raw_scopes.split()) if isinstance(raw_scopes, str) else frozenset()
        return Principal(subject=subject, tenant_id=tenant_id, scopes=scopes)
    except (PyJWTError, ValueError, RuntimeError) as exc:
        raise HTTPException(status_code=401, detail="Invalid access token") from exc


def require_scope(required_scope: str):
    def dependency(principal: Principal = Depends(get_current_principal)) -> Principal:
        if required_scope not in principal.scopes:
            raise HTTPException(status_code=403, detail="Insufficient scope")
        return principal
    return dependency
