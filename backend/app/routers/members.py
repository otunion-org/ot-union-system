import uuid

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Member
from app.schemas import MemberRead
from app.security import Principal, require_scope

router = APIRouter(prefix="/members", tags=["member-directory"])


@router.get("", response_model=list[MemberRead])
def list_members(
    q: str | None = Query(default=None, min_length=1, max_length=50),
    status: str | None = Query(default=None, min_length=1, max_length=24),
    circle_id: uuid.UUID | None = None,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=200),
    principal: Principal = Depends(require_scope("members:read")),
    db: Session = Depends(get_db),
) -> list[Member]:
    """Read-only, tenant-scoped directory with safe filters and pagination.

    Member creation, enrollment, status changes, profile edits and circle
    assignment belong to the separate membership application. This endpoint
    exposes only the synchronized read model to authorized union leaders.
    Search is limited to membership number; personal data is not searchable
    until privacy scopes and the external API contract are approved.
    """
    tenant_id = uuid.UUID(principal.tenant_id)
    statement = select(Member).where(Member.tenant_id == tenant_id)

    if q:
        statement = statement.where(Member.membership_number.ilike(f"%{q.strip()}%"))
    if status:
        statement = statement.where(Member.status == status)
    if circle_id:
        statement = statement.where(Member.circle_id == circle_id)

    statement = (
        statement.order_by(Member.created_at.desc())
        .offset(offset)
        .limit(limit)
    )
    return list(db.scalars(statement).all())


@router.get("/{member_id}", response_model=MemberRead)
def get_member(
    member_id: uuid.UUID,
    principal: Principal = Depends(require_scope("members:read")),
    db: Session = Depends(get_db),
) -> Member:
    tenant_id = uuid.UUID(principal.tenant_id)
    member = db.scalar(
        select(Member).where(
            Member.id == member_id,
            Member.tenant_id == tenant_id,
        )
    )
    if member is None:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Member not found")
    return member
