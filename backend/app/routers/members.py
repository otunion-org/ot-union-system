import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import AuditEvent, Circle, Member
from app.schemas import MemberCreate, MemberRead, MemberStatusUpdate
from app.security import Principal, require_scope

router = APIRouter(prefix="/members", tags=["members"])


@router.get("", response_model=list[MemberRead])
def list_members(
    principal: Principal = Depends(require_scope("members:read")),
    db: Session = Depends(get_db),
) -> list[Member]:
    tenant_id = uuid.UUID(principal.tenant_id)
    return list(db.scalars(
        select(Member).where(Member.tenant_id == tenant_id)
        .order_by(Member.created_at.desc()).limit(200)
    ).all())


@router.post("", response_model=MemberRead, status_code=status.HTTP_201_CREATED)
def create_member(
    payload: MemberCreate,
    principal: Principal = Depends(require_scope("members:write")),
    db: Session = Depends(get_db),
) -> Member:
    tenant_id = uuid.UUID(principal.tenant_id)
    if payload.circle_id is not None:
        circle = db.scalar(select(Circle).where(
            Circle.id == payload.circle_id,
            Circle.tenant_id == tenant_id,
            Circle.is_active.is_(True),
        ))
        if circle is None:
            raise HTTPException(status_code=404, detail="Active circle not found")
    member = Member(
        tenant_id=tenant_id,
        circle_id=payload.circle_id,
        membership_number=payload.membership_number,
        status="pending",
    )
    db.add(member)
    try:
        db.flush()
        db.add(AuditEvent(
            tenant_id=tenant_id, actor_subject=principal.subject,
            action="member.created", target_type="member", target_id=str(member.id),
        ))
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="Membership number already exists") from exc
    db.refresh(member)
    return member


@router.patch("/{member_id}/status", response_model=MemberRead)
def update_member_status(
    member_id: uuid.UUID,
    payload: MemberStatusUpdate,
    principal: Principal = Depends(require_scope("members:write")),
    db: Session = Depends(get_db),
) -> Member:
    tenant_id = uuid.UUID(principal.tenant_id)
    member = db.scalar(select(Member).where(
        Member.id == member_id, Member.tenant_id == tenant_id,
    ))
    if member is None:
        raise HTTPException(status_code=404, detail="Member not found")
    old_status = member.status
    if old_status == payload.status:
        return member
    member.status = payload.status
    db.add(AuditEvent(
        tenant_id=tenant_id, actor_subject=principal.subject,
        action="member.status_changed", target_type="member", target_id=str(member.id),
    ))
    db.commit()
    db.refresh(member)
    return member
