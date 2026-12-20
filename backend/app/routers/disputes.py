import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import AuditEvent, DisputeCase, DisputeDeadlineEvent, DisputeHearing
from app.schemas import (
    DisputeCaseCreate,
    DisputeCaseRead,
    DisputeCaseStatusUpdate,\n    DisputeDeadlineEventCreate,\n    DisputeDeadlineEventRead,\n    DisputeDeadlineFilingUpdate,
    DisputeHearingCreate,
    DisputeHearingRead,
    DisputeHearingUpdate,
)
from app.security import Principal, require_scope

router = APIRouter(prefix="/disputes", tags=["dispute commission"])

_CASE_TRANSITIONS = {
    "received": {"jurisdiction_review", "withdrawn"},
    "jurisdiction_review": {"accepted_for_review", "referred", "withdrawn"},
    "accepted_for_review": {"hearing_scheduled", "under_review", "referred", "withdrawn"},
    "hearing_scheduled": {"under_review", "decision_recorded", "referred", "withdrawn"},
    "under_review": {"hearing_scheduled", "decision_recorded", "referred", "withdrawn"},
    "decision_recorded": {"closed"},
    "referred": {"closed"},
    "withdrawn": {"closed"},
    "closed": set(),
}

_HEARING_TRANSITIONS = {
    "scheduled": {"held", "postponed", "cancelled"},
    "postponed": {"scheduled", "cancelled"},
    "held": set(),
    "cancelled": set(),
}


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


def _hearing_for_tenant(
    db: Session, hearing_id: uuid.UUID, case_id: uuid.UUID, tenant_id: uuid.UUID
) -> DisputeHearing:
    hearing = db.scalar(
        select(DisputeHearing).where(
            DisputeHearing.id == hearing_id,
            DisputeHearing.case_id == case_id,
            DisputeHearing.tenant_id == tenant_id,
        )
    )
    if hearing is None:
        raise HTTPException(status_code=404, detail="Dispute hearing not found")
    return hearing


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
        if payload.status not in _CASE_TRANSITIONS.get(case.status, set()):
            raise HTTPException(status_code=409, detail="Invalid dispute workflow transition")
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
    if case.status in {"decision_recorded", "referred", "withdrawn", "closed"}:
        raise HTTPException(status_code=409, detail="Cannot schedule a hearing for a completed case")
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


@router.patch("/{case_id}/hearings/{hearing_id}", response_model=DisputeHearingRead)
def update_dispute_hearing(
    case_id: uuid.UUID,
    hearing_id: uuid.UUID,
    payload: DisputeHearingUpdate,
    principal: Principal = Depends(require_scope("disputes:hearings:write")),
    db: Session = Depends(get_db),
) -> DisputeHearing:
    tenant_id = uuid.UUID(principal.tenant_id)
    _case_for_tenant(db, case_id, tenant_id)
    hearing = _hearing_for_tenant(db, hearing_id, case_id, tenant_id)
    changes = payload.model_dump(exclude_unset=True)
    new_status = changes.pop("status", None)
    if new_status is not None and new_status != hearing.status:
        if new_status not in _HEARING_TRANSITIONS.get(hearing.status, set()):
            raise HTTPException(status_code=409, detail="Invalid hearing workflow transition")
        hearing.status = new_status
    for field, value in changes.items():
        setattr(hearing, field, value)
    if changes or new_status is not None:
        db.add(AuditEvent(
            tenant_id=tenant_id,
            actor_subject=principal.subject,
            action="dispute.hearing_updated",
            target_type="dispute_hearing",
            target_id=str(hearing.id),
        ))
        db.commit()
        db.refresh(hearing)
    return hearing



@router.get(
    "/{case_id}/deadlines",
    response_model=list[DisputeDeadlineEventRead],
)
def list_dispute_deadlines(
    case_id: uuid.UUID,
    principal: Principal = Depends(require_scope("disputes:read")),
    db: Session = Depends(get_db),
):
    tenant_id = uuid.UUID(principal.tenant_id)
    _case_for_tenant(db, case_id, tenant_id)
    return list(db.scalars(
        select(DisputeDeadlineEvent).where(
            DisputeDeadlineEvent.case_id == case_id,
            DisputeDeadlineEvent.tenant_id == tenant_id,
        ).order_by(DisputeDeadlineEvent.trigger_received_at)
    ).all())


@router.post(
    "/{case_id}/deadlines",
    response_model=DisputeDeadlineEventRead,
    status_code=status.HTTP_201_CREATED,
)
def create_dispute_deadline_event(
    case_id: uuid.UUID,
    payload: DisputeDeadlineEventCreate,
    principal: Principal = Depends(require_scope("disputes:deadlines:write")),
    db: Session = Depends(get_db),
):
    tenant_id = uuid.UUID(principal.tenant_id)
    case = _case_for_tenant(db, case_id, tenant_id)
    if payload.due_at <= payload.trigger_received_at:
        raise HTTPException(status_code=422, detail="Due date must be after the received timestamp")

    legal_basis = (
        "Хөдөлмөрийн тухай хуулийн 154.6; Засгийн газрын 2022 оны 153 дугаар тогтоолын хавсралтын 3.16"
        if payload.event_type == "unresolved_to_tripartite_10d"
        else
        "Хөдөлмөрийн тухай хуулийн 154.11; Засгийн газрын 2022 оны 153 дугаар тогтоолын хавсралтын 3.15"
    )
    event = DisputeDeadlineEvent(
        tenant_id=tenant_id,
        case_id=case.id,
        event_type=payload.event_type,
        legal_basis=legal_basis,
        trigger_received_at=payload.trigger_received_at,
        due_at=payload.due_at,
        due_date_verified_by=payload.due_date_verified_by,
        due_date_verification_ref=payload.due_date_verification_ref,
        status="open",
        created_by_subject=principal.subject,
    )
    db.add(event)
    try:
        db.flush()
        db.add(AuditEvent(
            tenant_id=tenant_id,
            actor_subject=principal.subject,
            action="dispute.deadline_event_created",
            target_type="dispute_deadline_event",
            target_id=str(event.id),
        ))
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="This statutory deadline event type is already registered for the case",
        ) from exc
    db.refresh(event)
    return event


@router.patch(
    "/{case_id}/deadlines/{deadline_id}/filed",
    response_model=DisputeDeadlineEventRead,
)
def mark_dispute_deadline_filed(
    case_id: uuid.UUID,
    deadline_id: uuid.UUID,
    payload: DisputeDeadlineFilingUpdate,
    principal: Principal = Depends(require_scope("disputes:deadlines:write")),
    db: Session = Depends(get_db),
):
    tenant_id = uuid.UUID(principal.tenant_id)
    _case_for_tenant(db, case_id, tenant_id)
    event = db.scalar(select(DisputeDeadlineEvent).where(
        DisputeDeadlineEvent.id == deadline_id,
        DisputeDeadlineEvent.case_id == case_id,
        DisputeDeadlineEvent.tenant_id == tenant_id,
    ))
    if event is None:
        raise HTTPException(status_code=404, detail="Deadline event not found")
    if event.status != "open":
        raise HTTPException(status_code=409, detail="Deadline event is already completed")
    if payload.filed_at < event.trigger_received_at:
        raise HTTPException(status_code=422, detail="Filing timestamp cannot precede the trigger timestamp")
    event.filed_at = payload.filed_at
    event.filing_document_ref = payload.filing_document_ref
    event.status = "filed"
    db.add(AuditEvent(
        tenant_id=tenant_id,
        actor_subject=principal.subject,
        action="dispute.deadline_filed",
        target_type="dispute_deadline_event",
        target_id=str(event.id),
    ))
    db.commit()
    db.refresh(event)
    return event
