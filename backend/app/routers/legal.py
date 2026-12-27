import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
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


@router.post("/information-requests", response_model=LegalRecordRead, status_code=status.HTTP_201_CREATED)
def create_information_request(
    payload: dict,
    principal: Principal = Depends(require_scope("legal:write")),
    db: Session = Depends(get_db),
):
    """Register a scoped collective-bargaining information request."""
    required = ("purpose", "agreement_clause", "period_start", "period_end", "requested_items")
    missing = [key for key in required if not payload.get(key)]
    if missing:
        raise HTTPException(status_code=422, detail={"message": "Required information is missing", "fields": missing})
    if payload["period_start"] > payload["period_end"]:
        raise HTTPException(status_code=422, detail="period_start must not be after period_end")
    items = payload["requested_items"]
    if not isinstance(items, list) or not all(isinstance(item, str) and item.strip() for item in items):
        raise HTTPException(status_code=422, detail="requested_items must be a list of non-empty strings")
    confidentiality = payload.get("confidentiality", "aggregated_anonymized")
    allowed = {"open", "restricted", "confidential", "aggregated_anonymized"}
    if confidentiality not in allowed:
        raise HTTPException(status_code=422, detail="Unsupported confidentiality classification")
    safe_payload = {
        "purpose": payload["purpose"],
        "agreement_clause": payload["agreement_clause"],
        "period_start": payload["period_start"],
        "period_end": payload["period_end"],
        "requested_items": items,
        "confidentiality": confidentiality,
        "lawful_use": payload.get("lawful_use", "Зөвхөн хамтын хэлэлцээ, хамтын гэрээний хэрэгжилтийн хяналтад ашиглана."),
        "response_due_date": payload.get("response_due_date"),
        "response_status": "pending",
        "employer_response": None,
        "refusal_reason": None,
    }
    tenant_id = uuid.UUID(principal.tenant_id)
    record = LegalRecord(
        tenant_id=tenant_id, form_code="LEG-COM-001",
        form_name="Хамтын хэлэлцээнд шаардлагатай мэдээлэл хүсэх бүртгэл",
        case_number=payload.get("case_number"), status="pending_response",
        payload=safe_payload, created_by=principal.subject,
    )
    db.add(record)
    db.flush()
    _audit(db, tenant_id, principal.subject, "collective_information_request.created", record.id)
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
    approval_payload = dict(record.payload or {})
    approval_payload["deadline_approval_note"] = payload.note
    record.payload = approval_payload
    _audit(db, tenant_id, principal.subject, "legal_deadline.approved", record.id)
    db.commit()
    db.refresh(record)
    return record
