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
    roles: frozenset[str] = frozenset()
    circle_id: str | None = None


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
        raw_roles = claims.get("roles", [])
        if isinstance(raw_roles, dict):
            raw_roles = raw_roles.get("roles", [])
        roles = frozenset(item for item in raw_roles if isinstance(item, str)) if isinstance(raw_roles, list) else frozenset()
        raw_circle_id = claims.get("circle_id")
        circle_id = str(uuid.UUID(raw_circle_id)) if isinstance(raw_circle_id, str) and raw_circle_id else None
        return Principal(subject=subject, tenant_id=tenant_id, scopes=scopes, roles=roles, circle_id=circle_id)
    except (PyJWTError, ValueError, RuntimeError) as exc:
        raise HTTPException(status_code=401, detail="Invalid access token") from exc


def require_scope(required_scope: str):
    def dependency(principal: Principal = Depends(get_current_principal)) -> Principal:
        if required_scope not in principal.scopes:
            raise HTTPException(status_code=403, detail="Insufficient scope")
        return principal
    return dependency


def enforce_circle_scope(principal: Principal, requested_circle_id: uuid.UUID | None = None) -> uuid.UUID | None:
    """Fail closed for circle leaders unless the signed token binds one circle."""
    if "circle_leader" not in principal.roles:
        return requested_circle_id
    if principal.circle_id is None:
        raise HTTPException(status_code=403, detail="Circle leader token is missing its assigned circle")
    assigned_circle_id = uuid.UUID(principal.circle_id)
    if requested_circle_id is not None and requested_circle_id != assigned_circle_id:
        raise HTTPException(status_code=403, detail="Access is limited to the assigned circle")
    return assigned_circle_id
