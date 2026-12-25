import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import AuditEvent, Meeting, MeetingAttendance
from app.schemas import MeetingAttendanceCreate, MeetingAttendanceRead, MeetingAttendanceStatusUpdate
from app.security import Principal, require_scope

router = APIRouter(prefix="/meetings", tags=["meeting-attendance"])


def _meeting(db: Session, meeting_id: uuid.UUID, tenant_id: uuid.UUID) -> Meeting:
    meeting = db.scalar(select(Meeting).where(
        Meeting.id == meeting_id, Meeting.tenant_id == tenant_id
    ))
    if meeting is None:
        raise HTTPException(status_code=404, detail="Meeting not found")
    return meeting


@router.get("/{meeting_id}/attendance", response_model=list[MeetingAttendanceRead])
def list_attendance(
    meeting_id: uuid.UUID,
    principal: Principal = Depends(require_scope("meetings:read")),
    db: Session = Depends(get_db),
):
    tenant_id = uuid.UUID(principal.tenant_id)
    _meeting(db, meeting_id, tenant_id)
    return list(db.scalars(
        select(MeetingAttendance).where(
            MeetingAttendance.tenant_id == tenant_id,
            MeetingAttendance.meeting_id == meeting_id,
        ).order_by(MeetingAttendance.display_name.asc())
    ).all())


@router.post("/{meeting_id}/attendance", response_model=MeetingAttendanceRead,
             status_code=status.HTTP_201_CREATED)
def create_attendance(
    meeting_id: uuid.UUID,
    payload: MeetingAttendanceCreate,
    principal: Principal = Depends(require_scope("meetings:write")),
    db: Session = Depends(get_db),
):
    tenant_id = uuid.UUID(principal.tenant_id)
    _meeting(db, meeting_id, tenant_id)
    record = MeetingAttendance(
        tenant_id=tenant_id, meeting_id=meeting_id,
        attendee_subject=payload.attendee_subject, display_name=payload.display_name,
        responsible_unit=payload.responsible_unit, status=payload.status,
        note=payload.note, recorded_by=principal.subject,
    )
    db.add(record)
    try:
        db.flush()
        db.add(AuditEvent(
            tenant_id=tenant_id, actor_subject=principal.subject,
            action="meeting.attendance_recorded", target_type="meeting_attendance",
            target_id=str(record.id),
        ))
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Attendance already recorded for this participant")
    db.refresh(record)
    return record


@router.patch("/attendance/{attendance_id}", response_model=MeetingAttendanceRead)
def update_attendance(
    attendance_id: uuid.UUID,
    payload: MeetingAttendanceStatusUpdate,
    principal: Principal = Depends(require_scope("meetings:write")),
    db: Session = Depends(get_db),
):
    tenant_id = uuid.UUID(principal.tenant_id)
    record = db.scalar(select(MeetingAttendance).where(
        MeetingAttendance.id == attendance_id,
        MeetingAttendance.tenant_id == tenant_id,
    ))
    if record is None:
        raise HTTPException(status_code=404, detail="Attendance record not found")
    record.status = payload.status
    record.note = payload.note
    db.add(AuditEvent(
        tenant_id=tenant_id, actor_subject=principal.subject,
        action="meeting.attendance_updated", target_type="meeting_attendance",
        target_id=str(record.id),
    ))
    db.commit()
    db.refresh(record)
    return record
