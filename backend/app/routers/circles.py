import uuid

from sqlalchemy import case, func, select
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import AuditEvent, Circle, Member
from app.schemas import CircleCreate, CircleRead, CircleSummaryRead, CircleUpdate
from app.security import Principal, enforce_circle_scope, require_scope

router = APIRouter(prefix="/circles", tags=["circles"])


def _audit(db: Session, tenant_id: uuid.UUID, actor: str, action: str, circle_id: uuid.UUID) -> None:
    db.add(AuditEvent(
        tenant_id=tenant_id,
        actor_subject=actor,
        action=action,
        target_type="circle",
        target_id=str(circle_id),
    ))


@router.get("", response_model=list[CircleRead])
def list_circles(
    principal: Principal = Depends(require_scope("circles:read")),
    db: Session = Depends(get_db),
) -> list[Circle]:
    tenant_id = uuid.UUID(principal.tenant_id)
    effective_circle_id = enforce_circle_scope(principal)
    conditions = [Circle.tenant_id == tenant_id]
    if effective_circle_id:
        conditions.append(Circle.id == effective_circle_id)
    return list(db.scalars(
        select(Circle).where(*conditions)
        .order_by(Circle.code.asc()).limit(100)
    ).all())


@router.get("/summary", response_model=list[CircleSummaryRead])
def circle_summary(
    principal: Principal = Depends(require_scope("circles:read")),
    db: Session = Depends(get_db),
) -> list[dict]:
    """Tenant-scoped aggregate only; member records remain read-only."""
    tenant_id = uuid.UUID(principal.tenant_id)
    effective_circle_id = enforce_circle_scope(principal)
    rows = db.execute(
        select(
            Circle.id,
            Circle.code,
            Circle.name,
            Circle.is_active,
            func.count(Member.id).label("members_total"),
            func.coalesce(func.sum(case((Member.status == "active", 1), else_=0)), 0).label("members_active"),
            func.coalesce(func.sum(case((Member.status == "pending", 1), else_=0)), 0).label("members_pending"),
        )
        .outerjoin(
            Member,
            (Member.circle_id == Circle.id) & (Member.tenant_id == tenant_id),
        )
        .where(Circle.tenant_id == tenant_id, *([Circle.id == effective_circle_id] if effective_circle_id else []))
        .group_by(Circle.id, Circle.code, Circle.name, Circle.is_active)
        .order_by(Circle.code.asc())
        .limit(100)
    ).all()
    return [
        {
            "circle_id": row.id,
            "code": row.code,
            "name": row.name,
            "is_active": row.is_active,
            "members_total": int(row.members_total or 0),
            "members_active": int(row.members_active or 0),
            "members_pending": int(row.members_pending or 0),
        }
        for row in rows
    ]


@router.post("", response_model=CircleRead, status_code=status.HTTP_201_CREATED)
def create_circle(
    payload: CircleCreate,
    principal: Principal = Depends(require_scope("circles:write")),
    db: Session = Depends(get_db),
) -> Circle:
    if "circle_leader" in principal.roles:
        raise HTTPException(status_code=403, detail="Circle leaders cannot create circles")
    tenant_id = uuid.UUID(principal.tenant_id)
    circle = Circle(tenant_id=tenant_id, code=payload.code, name=payload.name, is_active=True)
    db.add(circle)
    try:
        db.flush()
        _audit(db, tenant_id, principal.subject, "circle.created", circle.id)
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="Circle code already exists") from exc
    db.refresh(circle)
    return circle


@router.patch("/{circle_id}", response_model=CircleRead)
def update_circle(
    circle_id: uuid.UUID,
    payload: CircleUpdate,
    principal: Principal = Depends(require_scope("circles:write")),
    db: Session = Depends(get_db),
) -> Circle:
    if "circle_leader" in principal.roles:
        raise HTTPException(status_code=403, detail="Circle leaders cannot modify circle structure")
    tenant_id = uuid.UUID(principal.tenant_id)
    circle = db.scalar(select(Circle).where(Circle.id == circle_id, Circle.tenant_id == tenant_id))
    if circle is None:
        raise HTTPException(status_code=404, detail="Circle not found")
    changes = payload.model_dump(exclude_unset=True, exclude_none=True)
    if not changes:
        raise HTTPException(status_code=422, detail="At least one field is required")
    for key, value in changes.items():
        setattr(circle, key, value)
    try:
        _audit(db, tenant_id, principal.subject, "circle.updated", circle.id)
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="Circle code already exists") from exc
    db.refresh(circle)
    return circle
