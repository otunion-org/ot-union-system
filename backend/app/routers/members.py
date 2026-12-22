import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import AuditEvent, Circle, CircleUserAssignment, Member, UserAccount
from app.schemas import MemberCircleUpdate, MemberCreate, MemberRead, MemberStatusUpdate
from app.security import Principal, require_scope
from app.settings import settings

router = APIRouter(prefix="/members", tags=["members"])


def _accessible_circle_ids(db: Session, principal: Principal) -> set[uuid.UUID]:
    """Return the authenticated user's currently effective circle assignments."""
    account = db.scalar(select(UserAccount).where(
        UserAccount.tenant_id == uuid.UUID(principal.tenant_id),
        UserAccount.issuer == settings.oidc_issuer,
        UserAccount.subject == principal.subject,
        UserAccount.is_active.is_(True),
    ))
    if account is None:
        raise HTTPException(status_code=403, detail="Provisioned user account required")
    now = datetime.now(timezone.utc)
    return set(db.scalars(select(CircleUserAssignment.circle_id).where(
        CircleUserAssignment.tenant_id == uuid.UUID(principal.tenant_id),
        CircleUserAssignment.user_id == account.id,
        CircleUserAssignment.revoked_at.is_(None),
        CircleUserAssignment.valid_from <= now,
        or_(
            CircleUserAssignment.valid_until.is_(None),
            CircleUserAssignment.valid_until > now,
        ),
    )).all())


def _member_for_tenant(
    db: Session,
    member_id: uuid.UUID,
    tenant_id: uuid.UUID,
    allowed_circle_ids: set[uuid.UUID] | None = None,
) -> Member:
    statement = select(Member).where(
        Member.id == member_id,
        Member.tenant_id == tenant_id,
    )
    if allowed_circle_ids is not None:
        if not allowed_circle_ids:
            raise HTTPException(status_code=404, detail="Member not found")
        statement = statement.where(Member.circle_id.in_(allowed_circle_ids))
    member = db.scalar(statement)
    if member is None:
        raise HTTPException(status_code=404, detail="Member not found")
    return member


@router.get("", response_model=list[MemberRead])
def list_members(
    principal: Principal = Depends(require_scope("members:read")),
    db: Session = Depends(get_db),
) -> list[Member]:
    tenant_id = uuid.UUID(principal.tenant_id)
    statement = select(Member).where(Member.tenant_id == tenant_id)
    if "members:read:all" not in principal.scopes:
        circle_ids = _accessible_circle_ids(db, principal)
        if not circle_ids:
            return []
        statement = statement.where(Member.circle_id.in_(circle_ids))
    return list(db.scalars(
        statement.order_by(Member.created_at.desc()).limit(200)
    ).all())


@router.get("/{member_id}", response_model=MemberRead)
def get_member(
    member_id: uuid.UUID,
    principal: Principal = Depends(require_scope("members:read")),
    db: Session = Depends(get_db),
) -> Member:
    allowed = None if "members:read:all" in principal.scopes else _accessible_circle_ids(db, principal)
    return _member_for_tenant(db, member_id, uuid.UUID(principal.tenant_id), allowed)


@router.post("", response_model=MemberRead, status_code=status.HTTP_201_CREATED)
def create_member(
    payload: MemberCreate,
    principal: Principal = Depends(require_scope("members:write")),
    db: Session = Depends(get_db),
) -> Member:
    tenant_id = uuid.UUID(principal.tenant_id)
    if "members:write:all" not in principal.scopes:
        circle_ids = _accessible_circle_ids(db, principal)
        if payload.circle_id is None or payload.circle_id not in circle_ids:
            raise HTTPException(status_code=403, detail="Cannot create a member outside assigned circles")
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
    allowed = None if "members:write:all" in principal.scopes else _accessible_circle_ids(db, principal)
    member = _member_for_tenant(db, member_id, tenant_id, allowed)
    if member.status == payload.status:
        return member
    member.status = payload.status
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
    if "members:circle:transfer" not in principal.scopes:
        raise HTTPException(status_code=403, detail="Central circle-transfer permission required")
    tenant_id = uuid.UUID(principal.tenant_id)
    member = _member_for_tenant(db, member_id, tenant_id)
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
