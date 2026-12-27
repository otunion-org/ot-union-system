import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import AuditEvent, Meeting, MeetingMinutes
from app.schemas import MeetingMinutesCreate, MeetingMinutesRead
from app.security import Principal, require_scope

router = APIRouter(prefix="/meetings", tags=["meeting-minutes"])

@router.get("/{meeting_id}/minutes", response_model=list[MeetingMinutesRead])
def list_minutes(meeting_id: uuid.UUID, principal: Principal = Depends(require_scope("meetings:read")), db: Session = Depends(get_db)):
    tenant_id = uuid.UUID(principal.tenant_id)
    meeting = db.scalar(select(Meeting).where(Meeting.id == meeting_id, Meeting.tenant_id == tenant_id))
    if meeting is None:
        raise HTTPException(status_code=404, detail="Meeting not found")
    return list(db.scalars(select(MeetingMinutes).where(MeetingMinutes.tenant_id == tenant_id, MeetingMinutes.meeting_id == meeting_id).order_by(MeetingMinutes.version_number.desc())).all())

@router.post("/{meeting_id}/minutes", response_model=MeetingMinutesRead, status_code=status.HTTP_201_CREATED)
def create_minutes(meeting_id: uuid.UUID, payload: MeetingMinutesCreate, principal: Principal = Depends(require_scope("meetings:write")), db: Session = Depends(get_db)):
    tenant_id = uuid.UUID(principal.tenant_id)
    meeting = db.scalar(select(Meeting).where(Meeting.id == meeting_id, Meeting.tenant_id == tenant_id))
    if meeting is None:
        raise HTTPException(status_code=404, detail="Meeting not found")
    latest = db.scalar(select(func.max(MeetingMinutes.version_number)).where(MeetingMinutes.tenant_id == tenant_id, MeetingMinutes.meeting_id == meeting_id))
    record = MeetingMinutes(tenant_id=tenant_id, meeting_id=meeting_id, version_number=(latest or 0)+1, chairperson=payload.chairperson, secretary=payload.secretary, summary=payload.summary, discussion=payload.discussion, voting_record=payload.voting_record, resolutions=payload.resolutions, attachments_note=payload.attachments_note, status=payload.status, change_note=payload.change_note, created_by=principal.subject)
    db.add(record)
    db.flush()
    db.add(AuditEvent(tenant_id=tenant_id, actor_subject=principal.subject, action="meeting.minutes_revision_created", target_type="meeting_minutes", target_id=str(record.id)))
    db.commit()
    db.refresh(record)
    return record
