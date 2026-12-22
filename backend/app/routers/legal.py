import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import AuditEvent, LegalRecord
from app.schemas import LegalDeadlineApproval, LegalRecordCreate, LegalRecordRead
from app.security import Principal, require_scope

router = APIRouter(prefix="/legal-records", tags=["legal-case-management"])


def _audit(db: Session, tenant_id: uuid.UUID, actor: str, action: str, record_id: uuid.UUID) -> None:
    db.add(AuditEvent(tenant_id=tenant_id, actor_subject=actor, action=action,
                      target_type="legal_record", target_id=str(record_id)))


@router.get("", response_model=list[LegalRecordRead])
def list_legal_records(
    form_code: str | None = Query(default=None, max_length=24),
    case_number: str | None = Query(default=None, max_length=80),
    limit: int = Query(default=50, ge=1, le=200),
    principal: Principal = Depends(require_scope("legal:read")),
    db: Session = Depends(get_db),
):
    tenant_id = uuid.UUID(principal.tenant_id)
    stmt = select(LegalRecord).where(LegalRecord.tenant_id == tenant_id)
    if form_code:
        stmt = stmt.where(LegalRecord.form_code == form_code)
    if case_number:
        stmt = stmt.where(LegalRecord.case_number == case_number)
    return list(db.scalars(stmt.order_by(LegalRecord.created_at.desc()).limit(limit)).all())


@router.post("", response_model=LegalRecordRead, status_code=status.HTTP_201_CREATED)
def create_legal_record(
    payload: LegalRecordCreate,
    principal: Principal = Depends(require_scope("legal:write")),
    db: Session = Depends(get_db),
):
    tenant_id = uuid.UUID(principal.tenant_id)
    record = LegalRecord(
        tenant_id=tenant_id, form_code=payload.form_code, form_name=payload.form_name,
        case_number=payload.case_number, status=payload.status, payload=payload.payload,
        due_date=payload.due_date, deadline_approval="pending", created_by=principal.subject,
    )
    db.add(record)
    db.flush()
    _audit(db, tenant_id, principal.subject, "legal_record.created", record.id)
    db.commit()
    db.refresh(record)
    return record


@router.post("/{record_id}/approve-deadline", response_model=LegalRecordRead)
def approve_deadline(
    record_id: uuid.UUID,
    payload: LegalDeadlineApproval,
    principal: Principal = Depends(require_scope("legal:deadline:approve")),
    db: Session = Depends(get_db),
):
    tenant_id = uuid.UUID(principal.tenant_id)
    record = db.scalar(select(LegalRecord).where(
        LegalRecord.id == record_id, LegalRecord.tenant_id == tenant_id
    ))
    if record is None:
        raise HTTPException(status_code=404, detail="Legal record not found")
    record.due_date = payload.due_date
    record.deadline_approval = "approved"
    record.approved_by = principal.subject
    record.approved_at = datetime.now(timezone.utc)
    _audit(db, tenant_id, principal.subject, "legal_deadline.approved", record.id)
    db.commit()
    db.refresh(record)
    return record
