import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import AuditEvent, Circle, CircleUserAssignment, UserAccount
from app.schemas import (
    CircleUserAssignmentCreate,
    CircleUserAssignmentRead,
    CircleUserAssignmentRevoke,
)
from app.security import Principal, require_scope

router = APIRouter(prefix="/circle-assignments", tags=["circle assignments"])


@router.get("", response_model=list[CircleUserAssignmentRead])
def list_assignments(
    include_revoked: bool = False,
    include_inactive: bool = False,
    limit: int = Query(default=100, ge=1, le=200),
    principal: Principal = Depends(require_scope("circles:read")),
    db: Session = Depends(get_db),
) -> list[CircleUserAssignment]:
    now = datetime.now(timezone.utc)
    statement = select(CircleUserAssignment).where(
        CircleUserAssignment.tenant_id == uuid.UUID(principal.tenant_id)
    )
    if not include_revoked:
        statement = statement.where(CircleUserAssignment.revoked_at.is_(None))
    if not include_inactive:
        statement = statement.where(
            CircleUserAssignment.valid_from <= now,
            or_(
                CircleUserAssignment.valid_until.is_(None),
                CircleUserAssignment.valid_until > now,
            ),
        )
    return list(db.scalars(
        statement.order_by(CircleUserAssignment.created_at.desc()).limit(limit)
    ).all())


@router.post("", response_model=CircleUserAssignmentRead, status_code=status.HTTP_201_CREATED)
def assign_user_to_circle(
    payload: CircleUserAssignmentCreate,
    principal: Principal = Depends(require_scope("circles:write")),
    db: Session = Depends(get_db),
) -> CircleUserAssignment:
    tenant_id = uuid.UUID(principal.tenant_id)
    user = db.scalar(select(UserAccount).where(
        UserAccount.id == payload.user_id,
        UserAccount.tenant_id == tenant_id,
        UserAccount.is_active.is_(True),
    ))
    if user is None:
        raise HTTPException(status_code=404, detail="Active user account not found")
    circle = db.scalar(select(Circle).where(
        Circle.id == payload.circle_id,
        Circle.tenant_id == tenant_id,
        Circle.is_active.is_(True),
    ))
    if circle is None:
        raise HTTPException(status_code=404, detail="Active circle not found")

    now = datetime.now(timezone.utc)
    valid_from = payload.valid_from or now
    if payload.valid_until is not None and payload.valid_until <= valid_from:
        raise HTTPException(status_code=422, detail="valid_until must be after valid_from")
    assignment = CircleUserAssignment(
        tenant_id=tenant_id,
        user_id=user.id,
        circle_id=circle.id,
        assigned_by_subject=principal.subject,
        authority_ref=payload.authority_ref,
        valid_from=valid_from,
        valid_until=payload.valid_until,
    )
    db.add(assignment)
    try:
        db.flush()
        db.add(AuditEvent(
            tenant_id=tenant_id,
            actor_subject=principal.subject,
            action="circle_assignment.created",
            target_type="circle_user_assignment",
            target_id=str(assignment.id),
        ))
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="Circle assignment conflicts with a database constraint") from exc
    db.refresh(assignment)
    return assignment


@router.post("/{assignment_id}/revoke", response_model=CircleUserAssignmentRead)
def revoke_assignment(
    assignment_id: uuid.UUID,
    payload: CircleUserAssignmentRevoke,
    principal: Principal = Depends(require_scope("circles:write")),
    db: Session = Depends(get_db),
) -> CircleUserAssignment:
    tenant_id = uuid.UUID(principal.tenant_id)
    assignment = db.scalar(select(CircleUserAssignment).where(
        CircleUserAssignment.id == assignment_id,
        CircleUserAssignment.tenant_id == tenant_id,
    ))
    if assignment is None:
        raise HTTPException(status_code=404, detail="Circle assignment not found")
    if assignment.revoked_at is not None:
        raise HTTPException(status_code=409, detail="Circle assignment is already revoked")
    assignment.revoked_at = datetime.now(timezone.utc)
    assignment.revoked_by_subject = principal.subject
    assignment.revocation_reason = payload.reason
    db.add(AuditEvent(
        tenant_id=tenant_id,
        actor_subject=principal.subject,
        action="circle_assignment.revoked",
        target_type="circle_user_assignment",
        target_id=str(assignment.id),
    ))
    db.commit()
    db.refresh(assignment)
    return assignment
