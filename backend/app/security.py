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

# Role-to-permission mapping. IdP role claims must be explicitly assigned by an
# authorized administrator; a role name supplied by the client is never trusted.
ROLE_SCOPES: dict[str, frozenset[str]] = {
    "union_chair": frozenset({
        "members:read", "members:write", "circles:read", "circles:write",
        "documents:read", "documents:write", "documents:assign",
        "meetings:read", "meetings:write", "tasks:read", "tasks:write",
        "audit:read", "access:manage", "legal:read", "legal:write", "agreement:read", "agreement:write", "agreement:review", "agreement:approve", "agreement:evidence:read", "agreement:evidence:write", "legal:deadline:approve", "innovation:read", "innovation:write",
    }),
    "secretary": frozenset({
        "circles:read", "documents:read", "documents:write", "documents:assign", "innovation:read",
        "meetings:read", "meetings:write", "tasks:read", "tasks:write",
    }),
    "circle_leader": frozenset({
        "members:read", "circles:read", "meetings:read", "tasks:read", "tasks:write", "innovation:read",
    }),
    "finance_officer": frozenset({"finance:read", "finance:write"}),
    "legal_officer": frozenset({"legal:read", "legal:write", "legal:deadline:approve", "agreement:read", "agreement:review", "agreement:evidence:read", "agreement:evidence:write"}),
    "member": frozenset({"profile:read", "profile:write"}),
    "public": frozenset({"public:read"}),
}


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
    """Validate OIDC token and read server-issued role/circle claims."""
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
        raw_roles = claims.get("roles", [])
        raw_circle_id = claims.get("circle_id")
        if not isinstance(subject, str) or not subject:
            raise ValueError("Missing subject")
        if not isinstance(tenant_id, str) or not tenant_id:
            raise ValueError("Missing tenant_id")
        tenant_id = str(uuid.UUID(tenant_id))
        if not isinstance(raw_scopes, str):
            raise ValueError("Invalid scope claim")
        if not isinstance(raw_roles, list) or not all(isinstance(role, str) for role in raw_roles):
            raise ValueError("Invalid roles claim")
        circle_id = str(uuid.UUID(raw_circle_id)) if raw_circle_id else None
        return Principal(
            subject=subject,
            tenant_id=tenant_id,
            scopes=frozenset(raw_scopes.split()),
            roles=frozenset(raw_roles),
            circle_id=circle_id,
        )
    except (PyJWTError, ValueError, RuntimeError) as exc:
        raise HTTPException(status_code=401, detail="Invalid access token") from exc


def enforce_circle_scope(principal: Principal, requested_circle_id: uuid.UUID | None = None) -> uuid.UUID | None:
    """Restrict circle leaders to the circle assigned in their signed identity token."""
    if "circle_leader" not in principal.roles:
        return requested_circle_id
    if principal.circle_id is None:
        raise HTTPException(status_code=403, detail="Circle leader token is missing its assigned circle")
    assigned_circle_id = uuid.UUID(principal.circle_id)
    if requested_circle_id is not None and requested_circle_id != assigned_circle_id:
        raise HTTPException(status_code=403, detail="Access is limited to the assigned circle")
    return assigned_circle_id


def require_scope(required_scope: str):
    def dependency(principal: Principal = Depends(get_current_principal)) -> Principal:
        role_scopes = frozenset().union(*(ROLE_SCOPES.get(role, frozenset()) for role in principal.roles))
        if required_scope not in principal.scopes and required_scope not in role_scopes:
            raise HTTPException(status_code=403, detail="Insufficient scope")
        return principal
    return dependency


def enforce_circle_access(principal: Principal, member_circle_id: uuid.UUID | None) -> None:
    """Restrict circle leaders to their assigned circle; never trust client filters."""
    if "circle_leader" in principal.roles:
        if principal.circle_id is None or str(member_circle_id) != principal.circle_id:
            raise HTTPException(status_code=404, detail="Member not found")
