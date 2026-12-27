import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import AuditEvent, Circle, Member, MemberStatusHistory
from app.schemas import MemberCircleUpdate, MemberCreate, MemberRead, MemberStatusHistoryRead, MemberStatusUpdate
from app.security import Principal, enforce_circle_access, require_scope

router = APIRouter(prefix="/members", tags=["members"])


def _member_for_tenant(db: Session, member_id: uuid.UUID, principal: Principal) -> Member:
    member = db.scalar(select(Member).where(
        Member.id == member_id,
        Member.tenant_id == uuid.UUID(principal.tenant_id),
    ))
    if member is None:
        raise HTTPException(status_code=404, detail="Member not found")
    enforce_circle_access(principal, member.circle_id)
    return member


@router.get("", response_model=list[MemberRead])
def list_members(
    principal: Principal = Depends(require_scope("members:read")),
    db: Session = Depends(get_db),
) -> list[Member]:
    tenant_id = uuid.UUID(principal.tenant_id)
    statement = select(Member).where(Member.tenant_id == tenant_id)
    if "circle_leader" in principal.roles:
        if principal.circle_id is None:
            raise HTTPException(status_code=403, detail="Circle assignment is required")
        statement = statement.where(Member.circle_id == uuid.UUID(principal.circle_id))
    return list(db.scalars(
        statement.order_by(Member.created_at.desc()).limit(200)
    ).all())


@router.get("/{member_id}/status-history", response_model=list[MemberStatusHistoryRead])
def list_member_status_history(
    member_id: uuid.UUID,
    principal: Principal = Depends(require_scope("members:read")),
    db: Session = Depends(get_db),
) -> list[MemberStatusHistory]:
    member = _member_for_tenant(db, member_id, principal)
    return list(db.scalars(
        select(MemberStatusHistory).where(
            MemberStatusHistory.tenant_id == uuid.UUID(principal.tenant_id),
            MemberStatusHistory.member_id == member.id,
        ).order_by(MemberStatusHistory.changed_at.asc(), MemberStatusHistory.id.asc()).limit(200)
    ).all())


@router.get("/{member_id}", response_model=MemberRead)
def get_member(
    member_id: uuid.UUID,
    principal: Principal = Depends(require_scope("members:read")),
    db: Session = Depends(get_db),
) -> Member:
    return _member_for_tenant(db, member_id, principal)


@router.post("", response_model=MemberRead, status_code=status.HTTP_201_CREATED)
def create_member(
    payload: MemberCreate,
    principal: Principal = Depends(require_scope("members:write")),
    db: Session = Depends(get_db),
) -> Member:
    tenant_id = uuid.UUID(principal.tenant_id)
    if "circle_leader" in principal.roles:
        raise HTTPException(status_code=403, detail="Circle leaders cannot create member records")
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
        db.add(MemberStatusHistory(
            tenant_id=tenant_id, member_id=member.id, previous_status=None,
            new_status="pending", changed_by=principal.subject, note="Initial membership record",
        ))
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
    member = _member_for_tenant(db, member_id, principal)
    if "circle_leader" in principal.roles:
        raise HTTPException(status_code=403, detail="Circle leaders cannot change membership status")
    if member.status == payload.status:
        return member
    previous_status = member.status
    member.status = payload.status
    db.add(MemberStatusHistory(
        tenant_id=tenant_id, member_id=member.id, previous_status=previous_status,
        new_status=payload.status, changed_by=principal.subject,
    ))
    db.add(AuditEvent(
        tenant_id=tenant_id, actor_subject=principal.subject,
        action="member.status_changed", target_type="member", target_id=str(member.id),
    ))
    db.commit()
    db.refresh(member)
    return member


@router.patch("/{member_id}/circle", response_model=MemberRead)
def update_member_circle(
    member_id: uuid.UUID,
    payload: MemberCircleUpdate,
    principal: Principal = Depends(require_scope("members:write")),
    db: Session = Depends(get_db),
) -> Member:
    tenant_id = uuid.UUID(principal.tenant_id)
    member = _member_for_tenant(db, member_id, principal)
    if "circle_leader" in principal.roles:
        raise HTTPException(status_code=403, detail="Circle leaders cannot reassign members")
    if payload.circle_id is not None:
        circle = db.scalar(select(Circle).where(
            Circle.id == payload.circle_id,
            Circle.tenant_id == tenant_id,
            Circle.is_active.is_(True),
        ))
        if circle is None:
            raise HTTPException(status_code=404, detail="Active circle not found")
    if member.circle_id == payload.circle_id:
        return member
    member.circle_id = payload.circle_id
    db.add(AuditEvent(
        tenant_id=tenant_id, actor_subject=principal.subject,
        action="member.circle_changed", target_type="member", target_id=str(member.id),
    ))
    db.commit()
    db.refresh(member)
    return member
