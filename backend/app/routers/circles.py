import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Circle
from app.schemas import CircleCreate, CircleRead
from app.security import Principal, require_scope

router = APIRouter(prefix="/circles", tags=["circles"])


@router.get("", response_model=list[CircleRead])
def list_circles(
    principal: Principal = Depends(require_scope("circles:read")),
    db: Session = Depends(get_db),
) -> list[Circle]:
    tenant_id = uuid.UUID(principal.tenant_id)
    return list(
        db.scalars(
            select(Circle)
            .where(Circle.tenant_id == tenant_id)
            .order_by(Circle.code.asc())
            .limit(100)
        ).all()
    )


@router.post("", response_model=CircleRead, status_code=status.HTTP_201_CREATED)
def create_circle(
    payload: CircleCreate,
    principal: Principal = Depends(require_scope("circles:write")),
    db: Session = Depends(get_db),
) -> Circle:
    tenant_id = uuid.UUID(principal.tenant_id)
    circle = Circle(
        tenant_id=tenant_id,
        code=payload.code,
        name=payload.name,
        is_active=True,
    )
    db.add(circle)
    try:
        db.flush()
        from app.models import AuditEvent
        db.add(AuditEvent(
            tenant_id=tenant_id,
            actor_subject=principal.subject,
            action="circle.created",
            target_type="circle",
            target_id=str(circle.id),
        ))
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="Circle code already exists") from exc
    db.refresh(circle)
    return circle
