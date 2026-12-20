import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import AuditEvent, GovernanceAttendance, GovernanceDecision, GovernanceMeeting
from app.schemas import (
    GovernanceAttendanceCreate,\n    GovernanceAttendanceRead,\n    GovernanceDecisionCreate,
    GovernanceDecisionRead,
    GovernanceDecisionStatusUpdate,
    GovernanceMeetingCreate,
    GovernanceMeetingRead,
    GovernanceMeetingStatusUpdate,
)
from app.security import Principal, require_scope

router = APIRouter(prefix="/governance/meetings", tags=["internal governance meetings"])

_MEETING_STATUS_TRANSITIONS = {
    "planned": {"held", "postponed", "cancelled"},
    "postponed": {"held", "cancelled"},
    "held": set(),
    "cancelled": set(),
}
_DECISION_STATUS_TRANSITIONS = {
    "recorded": {"in_progress", "implemented", "cancelled"},
    "in_progress": {"implemented", "overdue", "cancelled"},
    "overdue": {"in_progress", "implemented", "cancelled"},
    "implemented": set(),
    "cancelled": set(),
}


def _meeting(db: Session, meeting_id: uuid.UUID, tenant_id: uuid.UUID) -> GovernanceMeeting:
    item = db.scalar(select(GovernanceMeeting).where(
        GovernanceMeeting.id == meeting_id,
        GovernanceMeeting.tenant_id == tenant_id,
    ))
    if item is None:
        raise HTTPException(status_code=404, detail="Governance meeting not found")
    return item


def _decision(db: Session, decision_id: uuid.UUID, tenant_id: uuid.UUID) -> GovernanceDecision:
    item = db.scalar(select(GovernanceDecision).where(
        GovernanceDecision.id == decision_id,
        GovernanceDecision.tenant_id == tenant_id,
    ))
    if item is None:
        raise HTTPException(status_code=404, detail="Governance decision not found")
    return item


@router.get("", response_model=list[GovernanceMeetingRead])
def list_meetings(
    meeting_type: str | None = Query(default=None, pattern="^(governing_body|circle|working_group)$"),
    limit: int = Query(default=100, ge=1, le=200),
    principal: Principal = Depends(require_scope("governance:read")),
    db: Session = Depends(get_db),
):
    query = select(GovernanceMeeting).where(
        GovernanceMeeting.tenant_id == uuid.UUID(principal.tenant_id)
    )
    if meeting_type:
        query = query.where(GovernanceMeeting.meeting_type == meeting_type)
    return list(db.scalars(query.order_by(GovernanceMeeting.scheduled_at.desc()).limit(limit)).all())


@router.post("", response_model=GovernanceMeetingRead, status_code=status.HTTP_201_CREATED)
def create_meeting(
    payload: GovernanceMeetingCreate,
    principal: Principal = Depends(require_scope("governance:write")),
    db: Session = Depends(get_db),
):
    tenant_id = uuid.UUID(principal.tenant_id)
    item = GovernanceMeeting(
        tenant_id=tenant_id,
        meeting_number=payload.meeting_number,
        meeting_type=payload.meeting_type,
        convening_body=payload.convening_body,
        title=payload.title,
        scheduled_at=payload.scheduled_at,
        status="planned",
        authority_basis_ref=payload.authority_basis_ref,
        agenda_document_ref=payload.agenda_document_ref,
        created_by_subject=principal.subject,
    )
    db.add(item)
    try:
        db.flush()
        db.add(AuditEvent(
            tenant_id=tenant_id, actor_subject=principal.subject,
            action="governance.meeting_created", target_type="governance_meeting",
            target_id=str(item.id),
        ))
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="Meeting number already exists") from exc
    db.refresh(item)
    return item


@router.patch("/{meeting_id}/status", response_model=GovernanceMeetingRead)
def update_meeting_status(
    meeting_id: uuid.UUID,
    payload: GovernanceMeetingStatusUpdate,
    principal: Principal = Depends(require_scope("governance:write")),
    db: Session = Depends(get_db),
):
    tenant_id = uuid.UUID(principal.tenant_id)
    item = _meeting(db, meeting_id, tenant_id)
    if payload.status not in _MEETING_STATUS_TRANSITIONS.get(item.status, set()):
        raise HTTPException(status_code=409, detail="Invalid meeting status transition")
    item.status = payload.status
    if payload.status == "held":
        item.held_at = datetime.now(timezone.utc)
    db.add(AuditEvent(
        tenant_id=tenant_id, actor_subject=principal.subject,
        action="governance.meeting_status_changed", target_type="governance_meeting",
        target_id=str(item.id),
    ))
    db.commit()
    db.refresh(item)
    return item


@router.post("/{meeting_id}/decisions", response_model=GovernanceDecisionRead, status_code=status.HTTP_201_CREATED)
def create_decision(
    meeting_id: uuid.UUID,
    payload: GovernanceDecisionCreate,
    principal: Principal = Depends(require_scope("governance:decisions:write")),
    db: Session = Depends(get_db),
):
    tenant_id = uuid.UUID(principal.tenant_id)
    meeting = _meeting(db, meeting_id, tenant_id)
    if meeting.status != "held":
        raise HTTPException(status_code=409, detail="Decisions can only be registered against a held meeting")
    item = GovernanceDecision(
        tenant_id=tenant_id, meeting_id=meeting.id,
        decision_number=payload.decision_number, decision_type=payload.decision_type,
        title=payload.title, resolution_summary=payload.resolution_summary,
        authority_basis_ref=payload.authority_basis_ref, effect_scope=payload.effect_scope,
        responsible_subject=payload.responsible_subject, due_at=payload.due_at,
        status="recorded", decision_document_ref=payload.decision_document_ref,
        created_by_subject=principal.subject,
    )
    db.add(item)
    try:
        db.flush()
        db.add(AuditEvent(
            tenant_id=tenant_id, actor_subject=principal.subject,
            action="governance.decision_created", target_type="governance_decision",
            target_id=str(item.id),
        ))
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="Decision number already exists") from exc
    db.refresh(item)
    return item


@router.get("/{meeting_id}/decisions", response_model=list[GovernanceDecisionRead])
def list_meeting_decisions(
    meeting_id: uuid.UUID,
    principal: Principal = Depends(require_scope("governance:read")),
    db: Session = Depends(get_db),
):
    tenant_id = uuid.UUID(principal.tenant_id)
    _meeting(db, meeting_id, tenant_id)
    return list(db.scalars(
        select(GovernanceDecision).where(
            GovernanceDecision.meeting_id == meeting_id,
            GovernanceDecision.tenant_id == tenant_id,
        ).order_by(GovernanceDecision.decision_number)
    ).all())


@router.patch("/decisions/{decision_id}/status", response_model=GovernanceDecisionRead)
def update_decision_status(
    decision_id: uuid.UUID,
    payload: GovernanceDecisionStatusUpdate,
    principal: Principal = Depends(require_scope("governance:decisions:write")),
    db: Session = Depends(get_db),
):
    tenant_id = uuid.UUID(principal.tenant_id)
    item = _decision(db, decision_id, tenant_id)
    if payload.status not in _DECISION_STATUS_TRANSITIONS.get(item.status, set()):
        raise HTTPException(status_code=409, detail="Invalid decision status transition")
    item.status = payload.status
    db.add(AuditEvent(
        tenant_id=tenant_id, actor_subject=principal.subject,
        action="governance.decision_status_changed", target_type="governance_decision",
        target_id=str(item.id),
    ))
    db.commit()
    db.refresh(item)
    return item



@router.post(
    "/{meeting_id}/attendance",
    response_model=GovernanceAttendanceRead,
    status_code=status.HTTP_201_CREATED,
)
def add_meeting_attendance(
    meeting_id: uuid.UUID,
    payload: GovernanceAttendanceCreate,
    principal: Principal = Depends(require_scope("governance:write")),
    db: Session = Depends(get_db),
):
    tenant_id = uuid.UUID(principal.tenant_id)
    meeting = _meeting(db, meeting_id, tenant_id)
    if meeting.status == "cancelled":
        raise HTTPException(status_code=409, detail="Cannot add attendance to a cancelled meeting")
    item = GovernanceAttendance(
        tenant_id=tenant_id,
        meeting_id=meeting.id,
        participant_subject=payload.participant_subject,
        participant_role=payload.participant_role,
        attendance_status=payload.attendance_status,
        recorded_by_subject=principal.subject,
    )
    db.add(item)
    try:
        db.flush()
        db.add(AuditEvent(
            tenant_id=tenant_id, actor_subject=principal.subject,
            action="governance.attendance_recorded", target_type="governance_attendance",
            target_id=str(item.id),
        ))
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="Attendance already recorded for this participant") from exc
    db.refresh(item)
    return item


@router.get("/{meeting_id}/attendance", response_model=list[GovernanceAttendanceRead])
def list_meeting_attendance(
    meeting_id: uuid.UUID,
    principal: Principal = Depends(require_scope("governance:read")),
    db: Session = Depends(get_db),
):
    tenant_id = uuid.UUID(principal.tenant_id)
    _meeting(db, meeting_id, tenant_id)
    return list(db.scalars(
        select(GovernanceAttendance).where(
            GovernanceAttendance.meeting_id == meeting_id,
            GovernanceAttendance.tenant_id == tenant_id,
        ).order_by(GovernanceAttendance.participant_role, GovernanceAttendance.participant_subject)
    ).all())
