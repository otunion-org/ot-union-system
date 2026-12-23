import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import RoleAssignment, UserAccount
from app.security import Principal, get_current_principal
from app.settings import settings

router = APIRouter(prefix="/auth", tags=["authentication"])


@router.get("/me")
def current_identity(
    principal: Principal = Depends(get_current_principal),
    db: Session = Depends(get_db),
) -> dict[str, object]:
    """Return the provisioned account and its effective, tenant-scoped roles."""
    tenant_id = uuid.UUID(principal.tenant_id)
    account = db.scalar(select(UserAccount).where(
        UserAccount.tenant_id == tenant_id,
        UserAccount.issuer == settings.oidc_issuer,
        UserAccount.subject == principal.subject,
        UserAccount.is_active.is_(True),
    ))
    # get_current_principal already enforces this invariant; keep a defensive
    # guard so this endpoint never exposes an incomplete identity context.
    if account is None:
        from fastapi import HTTPException
        raise HTTPException(status_code=403, detail="Provisioned user account required")

    now = datetime.now(timezone.utc)
    assignments = db.scalars(select(RoleAssignment.role).where(
        RoleAssignment.tenant_id == tenant_id,
        RoleAssignment.user_id == account.id,
        RoleAssignment.revoked_at.is_(None),
        RoleAssignment.valid_from <= now,
        or_(
            RoleAssignment.valid_until.is_(None),
            RoleAssignment.valid_until > now,
        ),
    ).order_by(RoleAssignment.role.asc())).all()
    return {
        "subject": principal.subject,
        "tenant_id": principal.tenant_id,
        "account_id": str(account.id),
        "scopes": sorted(principal.scopes),
        "roles": list(assignments),
    }
