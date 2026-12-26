import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import AuditEvent, LegalCase, LegalCaseEvent, Member
from app.schemas import (
    LegalCaseCreate, LegalCaseRead, LegalCaseEventCreate, LegalCaseEventRead,
    LegalCaseStatusUpdate,
)
from app.security import Principal, require_scope

router = APIRouter(prefix="/legal-cases", tags=["legal-cases"])


def _case(db: Session, case_id: uuid.UUID, tenant_id: uuid.UUID) -> LegalCase:
    row = db.scalar(select(LegalCase).where(
        LegalCase.id == case_id, LegalCase.tenant_id == tenant_id
    ))
    if row is None:
        raise HTTPException(status_code=404, detail="Legal case not found")
    return row


@router.get("", response_model=list[LegalCaseRead])
def list_cases(
    limit: int = Query(default=50, ge=1, le=200),
    case_status: str | None = Query(default=None, alias="status", max_length=24),
    principal: Principal = Depends(require_scope("legal:read")),
    db: Session = Depends(get_db),
):
    tenant_id = uuid.UUID(principal.tenant_id)
    query = select(LegalCase).where(LegalCase.tenant_id == tenant_id)
    if case_status:
        if case_status not in {"open", "in_progress", "pending", "closed"}:
            raise HTTPException(status_code=422, detail="Invalid case status")
        query = query.where(LegalCase.status == case_status)
    return list(db.scalars(query.order_by(LegalCase.opened_at.desc()).limit(limit)).all())


@router.post("", response_model=LegalCaseRead, status_code=status.HTTP_201_CREATED)
def create_case(
    payload: LegalCaseCreate,
    principal: Principal = Depends(require_scope("legal:write")),
    db: Session = Depends(get_db),
):
    tenant_id = uuid.UUID(principal.tenant_id)
    if payload.member_id:
        member = db.scalar(select(Member).where(
            Member.id == payload.member_id, Member.tenant_id == tenant_id
        ))
        if member is None:
            raise HTTPException(status_code=404, detail="Member not found")
    row = LegalCase(
        tenant_id=tenant_id, member_id=payload.member_id,
        case_number=payload.case_number, category=payload.category,
        title=payload.title, summary=payload.summary, assigned_to=payload.assigned_to,
        status="open", confidentiality="restricted", opened_by=principal.subject,
    )
    db.add(row)
    db.flush()
    db.add(LegalCaseEvent(
        tenant_id=tenant_id, case_id=row.id, event_type="note",
        note="Хэрэг нээв.", created_by=principal.subject,
    ))
    db.add(AuditEvent(
        tenant_id=tenant_id, actor_subject=principal.subject, action="legal_case.created",
        target_type="legal_case", target_id=str(row.id),
    ))
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="Case number already exists") from exc
    db.refresh(row)
    return row


@router.get("/{case_id}", response_model=LegalCaseRead)
def get_case(
    case_id: uuid.UUID,
    principal: Principal = Depends(require_scope("legal:read")),
    db: Session = Depends(get_db),
):
    return _case(db, case_id, uuid.UUID(principal.tenant_id))


@router.get("/{case_id}/events", response_model=list[LegalCaseEventRead])
def list_case_events(
    case_id: uuid.UUID,
    limit: int = Query(default=100, ge=1, le=200),
    principal: Principal = Depends(require_scope("legal:read")),
    db: Session = Depends(get_db),
):
    tenant_id = uuid.UUID(principal.tenant_id)
    _case(db, case_id, tenant_id)
    return list(db.scalars(select(LegalCaseEvent).where(
        LegalCaseEvent.tenant_id == tenant_id, LegalCaseEvent.case_id == case_id
    ).order_by(LegalCaseEvent.created_at.desc()).limit(limit)).all())


@router.post("/{case_id}/events", response_model=LegalCaseEventRead, status_code=status.HTTP_201_CREATED)
def add_case_event(
    case_id: uuid.UUID, payload: LegalCaseEventCreate,
    principal: Principal = Depends(require_scope("legal:write")),
    db: Session = Depends(get_db),
):
    tenant_id = uuid.UUID(principal.tenant_id)
    _case(db, case_id, tenant_id)
    row = LegalCaseEvent(
        tenant_id=tenant_id, case_id=case_id, event_type=payload.event_type,
        note=payload.note, created_by=principal.subject,
    )
    db.add(row)
    db.add(AuditEvent(
        tenant_id=tenant_id, actor_subject=principal.subject, action="legal_case.event_created",
        target_type="legal_case", target_id=str(case_id),
    ))
    db.commit()
    db.refresh(row)
    return row


@router.patch("/{case_id}/status", response_model=LegalCaseRead)
def update_case_status(
    case_id: uuid.UUID, payload: LegalCaseStatusUpdate,
    principal: Principal = Depends(require_scope("legal:write")),
    db: Session = Depends(get_db),
):
    tenant_id = uuid.UUID(principal.tenant_id)
    row = _case(db, case_id, tenant_id)
    previous = row.status
    row.status = payload.status
    row.closed_at = datetime.now(timezone.utc) if payload.status == "closed" else None
    db.add(LegalCaseEvent(
        tenant_id=tenant_id, case_id=case_id, event_type="status_change",
        note=f"Төлөв өөрчлөв: {previous} → {payload.status}", created_by=principal.subject,
    ))
    db.add(AuditEvent(
        tenant_id=tenant_id, actor_subject=principal.subject, action="legal_case.status_changed",
        target_type="legal_case", target_id=str(case_id),
    ))
    db.commit()
    db.refresh(row)
    return row
