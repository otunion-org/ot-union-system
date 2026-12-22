import uuid

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Circle, Member
from app.security import Principal, require_scope

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/summary")
def dashboard_summary(
    principal: Principal = Depends(require_scope("dashboard:read")),
    db: Session = Depends(get_db),
) -> dict:
    """Return tenant-scoped aggregate counts from the local read model only; never expose member identities. Live sync is not configured yet."""
    tenant_id = uuid.UUID(principal.tenant_id)

    total_members = db.scalar(
        select(func.count()).select_from(Member).where(Member.tenant_id == tenant_id)
    ) or 0
    active_members = db.scalar(
        select(func.count()).select_from(Member).where(
            Member.tenant_id == tenant_id, Member.status == "active"
        )
    ) or 0
    pending_members = db.scalar(
        select(func.count()).select_from(Member).where(
            Member.tenant_id == tenant_id, Member.status == "pending"
        )
    ) or 0
    active_circles = db.scalar(
        select(func.count()).select_from(Circle).where(
            Circle.tenant_id == tenant_id, Circle.is_active.is_(True)
        )
    ) or 0

    return {
        "members_total": total_members,
        "members_active": active_members,
        "members_pending": pending_members,
        "circles_active": active_circles,
    }
