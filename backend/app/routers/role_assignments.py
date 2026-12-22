import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import AuditEvent, RoleAssignment, UserAccount
from app.schemas import RoleAssignmentCreate, RoleAssignmentRead, RoleAssignmentRevoke
from app.security import Principal, require_scope

router = APIRouter(prefix="/role-assignments", tags=["role assignments"])


@router.get("", response_model=list[RoleAssignmentRead])
def list_role_assignments(
    include_revoked: bool = False,
    include_inactive: bool = False,
    limit: int = Query(default=100, ge=1, le=200),
    principal: Principal = Depends(require_scope("roles:read")),
    db: Session = Depends(get_db),
) -> list[RoleAssignment]:
    """Return currently effective assignments by default.

    include_inactive includes future and expired assignments.
    include_revoked independently includes revoked records.
    """
    now = datetime.now(timezone.utc)
    statement = select(RoleAssignment).where(
        RoleAssignment.tenant_id == uuid.UUID(principal.tenant_id)
    )
    if not include_revoked:
        statement = statement.where(RoleAssignment.revoked_at.is_(None))
    if not include_inactive:
        statement = statement.where(
            RoleAssignment.valid_from <= now,
            or_(
                RoleAssignment.valid_until.is_(None),
                RoleAssignment.valid_until > now,
            ),
        )
    return list(db.scalars(
        statement.order_by(RoleAssignment.created_at.desc()).limit(limit)
    ).all())


@router.post("", response_model=RoleAssignmentRead, status_code=status.HTTP_201_CREATED)
def grant_role(
    payload: RoleAssignmentCreate,
    principal: Principal = Depends(require_scope("roles:write")),
    db: Session = Depends(get_db),
) -> RoleAssignment:
    tenant_id = uuid.UUID(principal.tenant_id)
    user = db.scalar(select(UserAccount).where(
        UserAccount.id == payload.user_id,
        UserAccount.tenant_id == tenant_id,
        UserAccount.is_active.is_(True),
    ))
    if user is None:
        raise HTTPException(status_code=404, detail="Active user account not found")
    now = datetime.now(timezone.utc)
    valid_from = payload.valid_from or now
    if payload.valid_until is not None and payload.valid_until <= valid_from:
        raise HTTPException(status_code=422, detail="valid_until must be after valid_from")
    assignment = RoleAssignment(
        tenant_id=tenant_id,
        user_id=user.id,
        role=payload.role,
        granted_by_subject=principal.subject,
        authority_ref=payload.authority_ref,
        valid_from=valid_from,
        valid_until=payload.valid_until,
    )
    db.add(assignment)
    try:
        db.flush()
        db.add(AuditEvent(
            tenant_id=tenant_id, actor_subject=principal.subject,
            action="role.granted", target_type="role_assignment",
            target_id=str(assignment.id),
        ))
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="An active assignment for this user and role already exists") from exc
    db.refresh(assignment)
    return assignment


@router.post("/{assignment_id}/revoke", response_model=RoleAssignmentRead)
def revoke_role(
    assignment_id: uuid.UUID,
    payload: RoleAssignmentRevoke,
    principal: Principal = Depends(require_scope("roles:write")),
    db: Session = Depends(get_db),
) -> RoleAssignment:
    tenant_id = uuid.UUID(principal.tenant_id)
    assignment = db.scalar(select(RoleAssignment).where(
        RoleAssignment.id == assignment_id,
        RoleAssignment.tenant_id == tenant_id,
    ))
    if assignment is None:
        raise HTTPException(status_code=404, detail="Role assignment not found")
    if assignment.revoked_at is not None:
        raise HTTPException(status_code=409, detail="Role assignment is already revoked")
    assignment.revoked_at = datetime.now(timezone.utc)
    assignment.revoked_by_subject = principal.subject
    assignment.revocation_reason = payload.reason.strip()
    db.add(AuditEvent(
        tenant_id=tenant_id, actor_subject=principal.subject,
        action="role.revoked", target_type="role_assignment",
        target_id=str(assignment.id),
    ))
    db.commit()
    db.refresh(assignment)
    return assignment
