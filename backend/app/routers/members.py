import uuid

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Member
from app.schemas import MemberRead
from app.security import Principal, require_scope

router = APIRouter(prefix="/members", tags=["member-directory"])


@router.get("", response_model=list[MemberRead])
def list_members(
    principal: Principal = Depends(require_scope("members:read")),
    db: Session = Depends(get_db),
) -> list[Member]:
    """Read-only directory view.

    Member creation, enrollment, status changes and profile edits belong to
    the separate membership application. This API exposes the synchronized
    read model only to authorized union leaders.
    """
    tenant_id = uuid.UUID(principal.tenant_id)
    return list(
        db.scalars(
            select(Member)
            .where(Member.tenant_id == tenant_id)
            .order_by(Member.created_at.desc())
            .limit(200)
        ).all()
    )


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
