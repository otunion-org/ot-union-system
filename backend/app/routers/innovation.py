import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import AuditEvent, InnovationRecord
from app.schemas import INNOVATION_MODULES, InnovationRecordCreate, InnovationRecordRead, InnovationRecordUpdate
from app.security import Principal, enforce_circle_scope, require_scope

router = APIRouter(prefix="/innovation-records", tags=["twelve-innovation-modules"])


def _module_or_422(module_key: str) -> str:
    if module_key not in INNOVATION_MODULES:
        raise HTTPException(status_code=422, detail="Unknown OT UNION module")
    return module_key


@router.get("", response_model=list[InnovationRecordRead])
def list_records(
    module_key: str | None = Query(default=None),
    status_filter: str | None = Query(default=None, alias="status", max_length=40),
    limit: int = Query(default=50, ge=1, le=200),
    principal: Principal = Depends(require_scope("innovation:read")),
    db: Session = Depends(get_db),
):
    tenant_id = uuid.UUID(principal.tenant_id)
    stmt = select(InnovationRecord).where(InnovationRecord.tenant_id == tenant_id)
    circle_id = enforce_circle_scope(principal)
    if circle_id:
        stmt = stmt.where(InnovationRecord.payload["circle_id"].as_string() == str(circle_id))
    if module_key:
        stmt = stmt.where(InnovationRecord.module_key == _module_or_422(module_key))
    if status_filter:
        stmt = stmt.where(InnovationRecord.status == status_filter)
    return list(db.scalars(stmt.order_by(InnovationRecord.created_at.desc()).limit(limit)).all())


@router.post("", response_model=InnovationRecordRead, status_code=status.HTTP_201_CREATED)
def create_record(
    payload: InnovationRecordCreate,
    principal: Principal = Depends(require_scope("innovation:write")),
    db: Session = Depends(get_db),
):
    module_key = _module_or_422(payload.module_key)
    tenant_id = uuid.UUID(principal.tenant_id)
    record_payload = dict(payload.payload or {})
    circle_id = enforce_circle_scope(principal)
    if circle_id:
        record_payload["circle_id"] = str(circle_id)
    record = InnovationRecord(
        tenant_id=tenant_id, module_key=module_key, title=payload.title,
        status=payload.status, due_date=payload.due_date, payload=record_payload,
        created_by=principal.subject, updated_by=principal.subject,
    )
    db.add(record)
    db.flush()
    db.add(AuditEvent(tenant_id=tenant_id, actor_subject=principal.subject,
                      action="innovation_record.created", target_type=module_key, target_id=str(record.id)))
    db.commit()
    db.refresh(record)
    return record


@router.patch("/{record_id}", response_model=InnovationRecordRead)
def update_record(
    record_id: uuid.UUID,
    payload: InnovationRecordUpdate,
    principal: Principal = Depends(require_scope("innovation:write")),
    db: Session = Depends(get_db),
):
    tenant_id = uuid.UUID(principal.tenant_id)
    circle_id = enforce_circle_scope(principal)
    conditions = [InnovationRecord.id == record_id, InnovationRecord.tenant_id == tenant_id]
    if circle_id:
        conditions.append(InnovationRecord.payload["circle_id"].as_string() == str(circle_id))
    record = db.scalar(select(InnovationRecord).where(*conditions))
    if record is None:
        raise HTTPException(status_code=404, detail="Record not found")
    changes = payload.model_dump(exclude_unset=True)
    if not changes:
        raise HTTPException(status_code=422, detail="At least one field is required")
    if circle_id and "payload" in changes:
        updated_payload = dict(changes["payload"] or {})
        updated_payload["circle_id"] = str(circle_id)
        changes["payload"] = updated_payload
    for key, value in changes.items():
        setattr(record, key, value)
    record.updated_by = principal.subject
    record.updated_at = datetime.now(timezone.utc)
    db.add(AuditEvent(tenant_id=tenant_id, actor_subject=principal.subject,
                      action="innovation_record.updated", target_type=record.module_key, target_id=str(record.id)))
    db.commit()
    db.refresh(record)
    return record


@router.delete("/{record_id}", status_code=status.HTTP_204_NO_CONTENT)
def archive_record(
    record_id: uuid.UUID,
    principal: Principal = Depends(require_scope("innovation:write")),
    db: Session = Depends(get_db),
):
    tenant_id = uuid.UUID(principal.tenant_id)
    circle_id = enforce_circle_scope(principal)
    conditions = [InnovationRecord.id == record_id, InnovationRecord.tenant_id == tenant_id]
    if circle_id:
        conditions.append(InnovationRecord.payload["circle_id"].as_string() == str(circle_id))
    record = db.scalar(select(InnovationRecord).where(*conditions))
    if record is None:
        raise HTTPException(status_code=404, detail="Record not found")
    record.status = "archived"
    record.updated_by = principal.subject
    record.updated_at = datetime.now(timezone.utc)
    db.add(AuditEvent(tenant_id=tenant_id, actor_subject=principal.subject,
                      action="innovation_record.archived", target_type=record.module_key, target_id=str(record.id)))
    db.commit()

@router.get("/overdue", response_model=list[InnovationRecordRead])
def overdue_records(
    limit: int = Query(default=100, ge=1, le=500),
    principal: Principal = Depends(require_scope("innovation:read")),
    db: Session = Depends(get_db),
):
    """Return tenant-owned, dated records whose deadline has passed."""
    tenant_id = uuid.UUID(principal.tenant_id)
    now = datetime.now(timezone.utc)
    stmt = select(InnovationRecord).where(
        InnovationRecord.tenant_id == tenant_id,
        InnovationRecord.due_date.is_not(None),
        InnovationRecord.due_date < now,
        InnovationRecord.status.not_in(["done", "archived"]),
    )
    circle_id = enforce_circle_scope(principal)
    if circle_id:
        stmt = stmt.where(InnovationRecord.payload["circle_id"].as_string() == str(circle_id))
    stmt = stmt.order_by(InnovationRecord.due_date.asc()).limit(limit)
    return list(db.scalars(stmt).all())


@router.get("/due-soon", response_model=list[InnovationRecordRead])
def due_soon_records(
    days: int = Query(default=7, ge=1, le=90),
    limit: int = Query(default=100, ge=1, le=500),
    principal: Principal = Depends(require_scope("innovation:read")),
    db: Session = Depends(get_db),
):
    """Return tenant-owned records due within the requested number of days."""
    from datetime import timedelta
    tenant_id = uuid.UUID(principal.tenant_id)
    now = datetime.now(timezone.utc)
    stmt = select(InnovationRecord).where(
        InnovationRecord.tenant_id == tenant_id,
        InnovationRecord.due_date.is_not(None),
        InnovationRecord.due_date >= now,
        InnovationRecord.due_date <= now + timedelta(days=days),
        InnovationRecord.status.not_in(["done", "archived"]),
    )
    circle_id = enforce_circle_scope(principal)
    if circle_id:
        stmt = stmt.where(InnovationRecord.payload["circle_id"].as_string() == str(circle_id))
    stmt = stmt.order_by(InnovationRecord.due_date.asc()).limit(limit)
    return list(db.scalars(stmt).all())


# Typed workspace APIs: documents, meetings, minutes and task reports.
# These endpoints reuse the tenant-scoped, audited InnovationRecord store.
from pydantic import BaseModel, Field

class WorkspaceItemCreate(BaseModel):
    title: str = Field(min_length=2, max_length=240)
    status: str = Field(default="new", min_length=1, max_length=40)
    due_date: datetime | None = None
    payload: dict = Field(default_factory=dict)

class MeetingMinutesCreate(BaseModel):
    title: str = Field(default="Хурлын тэмдэглэл", min_length=2, max_length=240)
    content: str = Field(min_length=1, max_length=50000)
    meeting_date: datetime | None = None
    attendees: list[str] = Field(default_factory=list, max_length=300)
    decisions: list[str] = Field(default_factory=list, max_length=300)

def _workspace_list(module_key: str, principal: Principal, db: Session, limit: int = 100):
    tenant_id = uuid.UUID(principal.tenant_id)
    stmt = select(InnovationRecord).where(
        InnovationRecord.tenant_id == tenant_id,
        InnovationRecord.module_key == module_key,
        InnovationRecord.status != "archived",
    )
    circle_id = enforce_circle_scope(principal)
    if circle_id:
        stmt = stmt.where(InnovationRecord.payload["circle_id"].as_string() == str(circle_id))
    stmt = stmt.order_by(InnovationRecord.created_at.desc()).limit(limit)
    return list(db.scalars(stmt).all())

def _workspace_create(module_key: str, payload: WorkspaceItemCreate, principal: Principal, db: Session):
    tenant_id = uuid.UUID(principal.tenant_id)
    record_payload = dict(payload.payload or {})
    circle_id = enforce_circle_scope(principal)
    if circle_id:
        record_payload["circle_id"] = str(circle_id)
    record = InnovationRecord(
        tenant_id=tenant_id, module_key=module_key, title=payload.title,
        status=payload.status, due_date=payload.due_date, payload=record_payload,
        created_by=principal.subject, updated_by=principal.subject,
    )
    db.add(record)
    db.flush()
    db.add(AuditEvent(tenant_id=tenant_id, actor_subject=principal.subject,
        action=f"{module_key}.created", target_type=module_key, target_id=str(record.id)))
    db.commit()
    db.refresh(record)
    return record

@router.get("/documents", response_model=list[InnovationRecordRead])
def list_documents(
    limit: int = Query(default=100, ge=1, le=200),
    principal: Principal = Depends(require_scope("innovation:read")),
    db: Session = Depends(get_db),
):
    return _workspace_list("documents", principal, db, limit)

@router.post("/documents", response_model=InnovationRecordRead, status_code=status.HTTP_201_CREATED)
def create_document(
    payload: WorkspaceItemCreate,
    principal: Principal = Depends(require_scope("innovation:write")),
    db: Session = Depends(get_db),
):
    return _workspace_create("documents", payload, principal, db)

@router.get("/meetings", response_model=list[InnovationRecordRead])
def list_meetings(
    limit: int = Query(default=100, ge=1, le=200),
    principal: Principal = Depends(require_scope("innovation:read")),
    db: Session = Depends(get_db),
):
    return _workspace_list("meetings", principal, db, limit)

@router.post("/meetings", response_model=InnovationRecordRead, status_code=status.HTTP_201_CREATED)
def create_meeting(
    payload: WorkspaceItemCreate,
    principal: Principal = Depends(require_scope("innovation:write")),
    db: Session = Depends(get_db),
):
    return _workspace_create("meetings", payload, principal, db)

@router.get("/meetings/{meeting_id}/minutes", response_model=list[InnovationRecordRead])
def list_meeting_minutes(
    meeting_id: uuid.UUID,
    principal: Principal = Depends(require_scope("innovation:read")),
    db: Session = Depends(get_db),
):
    tenant_id = uuid.UUID(principal.tenant_id)
    circle_id = enforce_circle_scope(principal)
    meeting_conditions = [InnovationRecord.id == meeting_id, InnovationRecord.tenant_id == tenant_id,
                          InnovationRecord.module_key == "meetings"]
    if circle_id:
        meeting_conditions.append(InnovationRecord.payload["circle_id"].as_string() == str(circle_id))
    meeting = db.scalar(select(InnovationRecord).where(*meeting_conditions))
    if meeting is None:
        raise HTTPException(status_code=404, detail="Meeting not found")
    stmt = select(InnovationRecord).where(
        InnovationRecord.tenant_id == tenant_id, InnovationRecord.module_key == "minutes",
        InnovationRecord.payload["meeting_id"].as_string() == str(meeting_id),
        InnovationRecord.status != "archived",
    )
    if circle_id:
        stmt = stmt.where(InnovationRecord.payload["circle_id"].as_string() == str(circle_id))
    stmt = stmt.order_by(InnovationRecord.created_at.desc())
    return list(db.scalars(stmt).all())

@router.post("/meetings/{meeting_id}/minutes", response_model=InnovationRecordRead, status_code=status.HTTP_201_CREATED)
def create_meeting_minutes(
    meeting_id: uuid.UUID,
    payload: MeetingMinutesCreate,
    principal: Principal = Depends(require_scope("innovation:write")),
    db: Session = Depends(get_db),
):
    tenant_id = uuid.UUID(principal.tenant_id)
    circle_id = enforce_circle_scope(principal)
    meeting_conditions = [InnovationRecord.id == meeting_id, InnovationRecord.tenant_id == tenant_id,
                          InnovationRecord.module_key == "meetings"]
    if circle_id:
        meeting_conditions.append(InnovationRecord.payload["circle_id"].as_string() == str(circle_id))
    meeting = db.scalar(select(InnovationRecord).where(*meeting_conditions))
    if meeting is None:
        raise HTTPException(status_code=404, detail="Meeting not found")
    record = InnovationRecord(
        tenant_id=tenant_id, module_key="minutes", title=payload.title, status="draft",
        payload={"meeting_id": str(meeting_id), "circle_id": str(circle_id) if circle_id else None, "content": payload.content,
                 "meeting_date": payload.meeting_date.isoformat() if payload.meeting_date else None,
                 "attendees": payload.attendees, "decisions": payload.decisions},
        created_by=principal.subject, updated_by=principal.subject)
    db.add(record)
    db.flush()
    db.add(AuditEvent(tenant_id=tenant_id, actor_subject=principal.subject,
        action="minutes.created", target_type="minutes", target_id=str(record.id)))
    db.commit()
    db.refresh(record)
    return record

@router.get("/tasks/reports", response_model=list[InnovationRecordRead])
def list_task_reports(
    limit: int = Query(default=100, ge=1, le=200),
    principal: Principal = Depends(require_scope("innovation:read")),
    db: Session = Depends(get_db),
):
    return _workspace_list("task_reports", principal, db, limit)

@router.post("/tasks/reports", response_model=InnovationRecordRead, status_code=status.HTTP_201_CREATED)
def create_task_report(
    payload: WorkspaceItemCreate,
    principal: Principal = Depends(require_scope("innovation:write")),
    db: Session = Depends(get_db),
):
    return _workspace_create("task_reports", payload, principal, db)
