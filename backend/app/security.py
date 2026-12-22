from dataclasses import dataclass
from functools import lru_cache
from typing import Any
import re
import uuid

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt import PyJWKClient, PyJWTError

from app.settings import settings

bearer = HTTPBearer(auto_error=False)
_SCOPE_PATTERN = re.compile(r"^[A-Za-z0-9:_-]+$")


@dataclass(frozen=True)
class Principal:
    subject: str
    tenant_id: str
    scopes: frozenset[str]


@lru_cache(maxsize=1)
def _jwks_client() -> PyJWKClient:
    if not settings.oidc_jwks_url:
        raise RuntimeError("OIDC_JWKS_URL is not configured")
    return PyJWKClient(settings.oidc_jwks_url, cache_keys=True, timeout=5)


def get_current_principal(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
) -> Principal:
    """Validate an OIDC access token and fail closed when identity is not configured."""
    if not settings.oidc_issuer or not settings.oidc_audience or not settings.oidc_jwks_url:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Identity provider is not configured",
        )
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(status_code=401, detail="Bearer token required")

    token = credentials.credentials
    if len(token) > 16_384 or not token:
        raise HTTPException(status_code=401, detail="Invalid access token")

    try:
        signing_key = _jwks_client().get_signing_key_from_jwt(token)
        claims: dict[str, Any] = jwt.decode(
            token,
            signing_key.key,
            algorithms=["RS256"],
            issuer=settings.oidc_issuer,
            audience=settings.oidc_audience,
            options={"require": ["exp", "iat", "iss", "aud", "sub"]},
        )
        subject = claims.get("sub")
        tenant_claim = claims.get("tenant_id")
        raw_scopes = claims.get("scope", "")
        if not isinstance(subject, str) or not subject.strip() or len(subject) > 255:
            raise ValueError("Invalid subject")
        if not isinstance(tenant_claim, str):
            raise ValueError("Missing tenant_id")
        tenant_id = str(uuid.UUID(tenant_claim))
        if not isinstance(raw_scopes, str):
            raise ValueError("Invalid scope claim")
        scope_items = raw_scopes.split()
        if any(not _SCOPE_PATTERN.fullmatch(item) for item in scope_items):
            raise ValueError("Invalid scope value")
        if len(scope_items) != len(set(scope_items)):
            raise ValueError("Duplicate scope value")
        return Principal(subject=subject, tenant_id=tenant_id, scopes=frozenset(scope_items))
    except (PyJWTError, ValueError, RuntimeError) as exc:
        raise HTTPException(status_code=401, detail="Invalid access token") from exc


def require_scope(required_scope: str):
    if not _SCOPE_PATTERN.fullmatch(required_scope):
        raise ValueError("Invalid required scope")

    def dependency(principal: Principal = Depends(get_current_principal)) -> Principal:
        if required_scope not in principal.scopes:
            raise HTTPException(status_code=403, detail="Insufficient scope")
        return principal

    return dependency
