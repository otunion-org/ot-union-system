import uuid
from datetime import datetime, timezone
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import AuditEvent, DisputeCase, DisputeHearing
from app.schemas import (
    DisputeCaseCreate,
    DisputeCaseRead,
    DisputeCaseStatusUpdate,
    DisputeHearingCreate,
    DisputeHearingRead,
)
from app.security import Principal, require_scope

router = APIRouter(prefix="/disputes", tags=["dispute commission"])


def _case_for_tenant(db: Session, case_id: uuid.UUID, tenant_id: uuid.UUID) -> DisputeCase:
    case = db.scalar(
        select(DisputeCase).where(
            DisputeCase.id == case_id,
            DisputeCase.tenant_id == tenant_id,
        )
    )
    if case is None:
        raise HTTPException(status_code=404, detail="Dispute case not found")
    return case


@router.get("", response_model=list[DisputeCaseRead])
def list_dispute_cases(
    limit: int = Query(default=100, ge=1, le=200),
    principal: Principal = Depends(require_scope("disputes:read")),
    db: Session = Depends(get_db),
) -> list[DisputeCase]:
    tenant_id = uuid.UUID(principal.tenant_id)
    return list(
        db.scalars(
            select(DisputeCase)
            .where(DisputeCase.tenant_id == tenant_id)
            .order_by(DisputeCase.received_at.desc())
            .limit(limit)
        ).all()
    )


@router.post("", response_model=DisputeCaseRead, status_code=status.HTTP_201_CREATED)
def create_dispute_case(
    payload: DisputeCaseCreate,
    principal: Principal = Depends(require_scope("disputes:write")),
    db: Session = Depends(get_db),
) -> DisputeCase:
    tenant_id = uuid.UUID(principal.tenant_id)
    case = DisputeCase(
        tenant_id=tenant_id,
        case_number=payload.case_number,
        case_type=payload.case_type,
        issue_category=payload.issue_category,
        status="received",
        received_at=datetime.now(timezone.utc),
        deadline_at=payload.deadline_at,
        assigned_to_subject=payload.assigned_to_subject,
        secure_record_ref=payload.secure_record_ref,
        created_by_subject=principal.subject,
    )
    db.add(case)
    try:
        db.flush()
        db.add(AuditEvent(
            tenant_id=tenant_id,
            actor_subject=principal.subject,
            action="dispute.case_created",
            target_type="dispute_case",
            target_id=str(case.id),
        ))
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="Dispute case number already exists") from exc
    db.refresh(case)
    return case


@router.get("/{case_id}", response_model=DisputeCaseRead)
def get_dispute_case(
    case_id: uuid.UUID,
    principal: Principal = Depends(require_scope("disputes:read")),
    db: Session = Depends(get_db),
) -> DisputeCase:
    return _case_for_tenant(db, case_id, uuid.UUID(principal.tenant_id))


@router.patch("/{case_id}/status", response_model=DisputeCaseRead)
def update_dispute_case_status(
    case_id: uuid.UUID,
    payload: DisputeCaseStatusUpdate,
    principal: Principal = Depends(require_scope("disputes:write")),
    db: Session = Depends(get_db),
) -> DisputeCase:
    tenant_id = uuid.UUID(principal.tenant_id)
    case = _case_for_tenant(db, case_id, tenant_id)
    if case.status != payload.status:
        case.status = payload.status
        db.add(AuditEvent(
            tenant_id=tenant_id,
            actor_subject=principal.subject,
            action="dispute.case_status_changed",
            target_type="dispute_case",
            target_id=str(case.id),
        ))
        db.commit()
        db.refresh(case)
    return case


@router.post(
    "/{case_id}/hearings",
    response_model=DisputeHearingRead,
    status_code=status.HTTP_201_CREATED,
)
def create_dispute_hearing(
    case_id: uuid.UUID,
    payload: DisputeHearingCreate,
    principal: Principal = Depends(require_scope("disputes:hearings:write")),
    db: Session = Depends(get_db),
) -> DisputeHearing:
    tenant_id = uuid.UUID(principal.tenant_id)
    case = _case_for_tenant(db, case_id, tenant_id)
    hearing = DisputeHearing(
        tenant_id=tenant_id,
        case_id=case.id,
        hearing_type=payload.hearing_type,
        scheduled_at=payload.scheduled_at,
        location_code=payload.location_code,
        status="scheduled",
        notice_sent_at=payload.notice_sent_at,
        agenda_document_ref=payload.agenda_document_ref,
        created_by_subject=principal.subject,
    )
    db.add(hearing)
    db.flush()
    db.add(AuditEvent(
        tenant_id=tenant_id,
        actor_subject=principal.subject,
        action="dispute.hearing_scheduled",
        target_type="dispute_hearing",
        target_id=str(hearing.id),
    ))
    db.commit()
    db.refresh(hearing)
    return hearing


@router.get("/{case_id}/hearings", response_model=list[DisputeHearingRead])
def list_dispute_hearings(
    case_id: uuid.UUID,
    principal: Principal = Depends(require_scope("disputes:read")),
    db: Session = Depends(get_db),
) -> list[DisputeHearing]:
    tenant_id = uuid.UUID(principal.tenant_id)
    _case_for_tenant(db, case_id, tenant_id)
    return list(
        db.scalars(
            select(DisputeHearing)
            .where(
                DisputeHearing.case_id == case_id,
                DisputeHearing.tenant_id == tenant_id,
            )
            .order_by(DisputeHearing.scheduled_at.desc())
        ).all()
    )
