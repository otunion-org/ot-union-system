import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import AuditEvent, Meeting, MeetingDecision
from app.schemas import MeetingCreate, MeetingDecisionCreate, MeetingDecisionRead, MeetingDecisionStatusUpdate, MeetingRead
from app.security import Principal, require_scope

router = APIRouter(prefix="/meetings", tags=["meetings"])


def _meeting(db: Session, meeting_id: uuid.UUID, tenant_id: uuid.UUID) -> Meeting:
    record = db.scalar(select(Meeting).where(
        Meeting.id == meeting_id, Meeting.tenant_id == tenant_id
    ))
    if record is None:
        raise HTTPException(status_code=404, detail="Meeting not found")
    return record


@router.get("", response_model=list[MeetingRead])
def list_meetings(
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    principal: Principal = Depends(require_scope("meetings:read")),
    db: Session = Depends(get_db),
) -> list[Meeting]:
    tenant_id = uuid.UUID(principal.tenant_id)
    return list(db.scalars(
        select(Meeting).where(Meeting.tenant_id == tenant_id)
        .order_by(Meeting.starts_at.desc()).offset(offset).limit(limit)
    ).all())


@router.post("", response_model=MeetingRead, status_code=status.HTTP_201_CREATED)
def create_meeting(
    payload: MeetingCreate,
    principal: Principal = Depends(require_scope("meetings:write")),
    db: Session = Depends(get_db),
) -> Meeting:
    tenant_id = uuid.UUID(principal.tenant_id)
    record = Meeting(
        tenant_id=tenant_id, title=payload.title, meeting_type=payload.meeting_type,
        starts_at=payload.starts_at, location=payload.location, agenda=payload.agenda,
        status="planned", created_by=principal.subject,
    )
    db.add(record)
    db.flush()
    db.add(AuditEvent(
        tenant_id=tenant_id, actor_subject=principal.subject,
        action="meeting.created", target_type="meeting", target_id=str(record.id),
    ))
    db.commit()
    db.refresh(record)
    return record


@router.get("/{meeting_id}/decisions", response_model=list[MeetingDecisionRead])
def list_meeting_decisions(
    meeting_id: uuid.UUID,
    principal: Principal = Depends(require_scope("meetings:read")),
    db: Session = Depends(get_db),
) -> list[MeetingDecision]:
    tenant_id = uuid.UUID(principal.tenant_id)
    _meeting(db, meeting_id, tenant_id)
    return list(db.scalars(
        select(MeetingDecision).where(
            MeetingDecision.meeting_id == meeting_id,
            MeetingDecision.tenant_id == tenant_id,
        ).order_by(MeetingDecision.created_at.asc())
    ).all())


@router.post("/{meeting_id}/decisions", response_model=MeetingDecisionRead, status_code=status.HTTP_201_CREATED)
def create_meeting_decision(
    meeting_id: uuid.UUID,
    payload: MeetingDecisionCreate,
    principal: Principal = Depends(require_scope("meetings:write")),
    db: Session = Depends(get_db),
) -> MeetingDecision:
    tenant_id = uuid.UUID(principal.tenant_id)
    _meeting(db, meeting_id, tenant_id)
    decision = MeetingDecision(
        tenant_id=tenant_id, meeting_id=meeting_id,
        decision_text=payload.decision_text, owner_subject=payload.owner_subject,
        responsible_unit=payload.responsible_unit, due_date=payload.due_date,
        status="open", created_by=principal.subject,
    )
    db.add(decision)
    db.flush()
    db.add(AuditEvent(
        tenant_id=tenant_id, actor_subject=principal.subject,
        action="meeting.decision_created", target_type="meeting_decision",
        target_id=str(decision.id),
    ))
    db.commit()
    db.refresh(decision)
    return decision


@router.patch("/decisions/{decision_id}/status", response_model=MeetingDecisionRead)
def update_meeting_decision_status(
    decision_id: uuid.UUID,
    payload: MeetingDecisionStatusUpdate,
    principal: Principal = Depends(require_scope("meetings:write")),
    db: Session = Depends(get_db),
) -> MeetingDecision:
    tenant_id = uuid.UUID(principal.tenant_id)
    decision = db.scalar(select(MeetingDecision).where(
        MeetingDecision.id == decision_id, MeetingDecision.tenant_id == tenant_id
    ))
    if decision is None:
        raise HTTPException(status_code=404, detail="Meeting decision not found")
    if decision.status in {"completed", "cancelled"} and payload.status != decision.status:
        raise HTTPException(status_code=409, detail="Terminal decision status cannot be reopened")
    if decision.status == payload.status:
        return decision
    previous = decision.status
    decision.status = payload.status
    db.add(AuditEvent(
        tenant_id=tenant_id, actor_subject=principal.subject,
        action="meeting.decision_status_changed", target_type="meeting_decision",
        target_id=str(decision.id),
    ))
    db.commit()
    db.refresh(decision)
    return decision
