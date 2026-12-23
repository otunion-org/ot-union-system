import uuid
from datetime import datetime, timezone

from fastapi import Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.authorization_models import Permission, RolePermission
from app.database import get_db
from app.models import RoleAssignment, Tenant, UserAccount
from app.security import Principal, get_current_principal
from app.settings import settings


def has_effective_permission(
    db: Session,
    principal: Principal,
    permission_code: str,
    *,
    now: datetime | None = None,
) -> bool:
    """Resolve a permission from active DB grants; unknown mappings deny by default.

    JWT scopes remain a coarse outer boundary. They cannot independently grant
    access: an active account, tenant, role assignment and explicit tenant role
    mapping must also exist. Circle/resource-level checks remain a separate gate.
    """
    if permission_code not in principal.scopes:
        return False

    try:
        tenant_id = uuid.UUID(principal.tenant_id)
    except (TypeError, ValueError):
        return False

    instant = now or datetime.now(timezone.utc)
    tenant = db.scalar(select(Tenant).where(
        Tenant.id == tenant_id,
        Tenant.is_active.is_(True),
    ))
    if tenant is None:
        return False

    account = db.scalar(select(UserAccount).where(
        UserAccount.tenant_id == tenant_id,
        UserAccount.issuer == settings.oidc_issuer,
        UserAccount.subject == principal.subject,
        UserAccount.is_active.is_(True),
    ))
    if account is None:
        return False

    statement = (
        select(Permission.id)
        .join(RolePermission, RolePermission.permission_id == Permission.id)
        .join(
            RoleAssignment,
            (RoleAssignment.tenant_id == RolePermission.tenant_id)
            & (RoleAssignment.role == RolePermission.role),
        )
        .where(
            Permission.code == permission_code,
            Permission.is_active.is_(True),
            RolePermission.tenant_id == tenant_id,
            RoleAssignment.tenant_id == tenant_id,
            RoleAssignment.user_id == account.id,
            RoleAssignment.revoked_at.is_(None),
            RoleAssignment.valid_from <= instant,
            (RoleAssignment.valid_until.is_(None) | (RoleAssignment.valid_until > instant)),
        )
        .limit(1)
    )
    return db.scalar(statement) is not None


def require_permission(permission_code: str):
    """Require both the token's coarse scope and an effective DB permission."""
    if not permission_code or len(permission_code) > 100:
        raise ValueError("Invalid permission code")

    def dependency(
        principal: Principal = Depends(get_current_principal),
        db: Session = Depends(get_db),
    ) -> Principal:
        if not has_effective_permission(db, principal, permission_code):
            raise HTTPException(status_code=403, detail="Permission is not granted")
        return principal

    return dependency
