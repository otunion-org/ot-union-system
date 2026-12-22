import uuid
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import AuditEvent, Document
from app.schemas import AuditEventRead, DocumentCreate, DocumentDeadlineSummary, DocumentOwnerUpdate, DocumentRead, DocumentStatusUpdate
from app.security import Principal, require_scope

router = APIRouter(prefix="/documents", tags=["documents"])


def _document_for_tenant(db: Session, document_uuid: uuid.UUID, tenant_id: uuid.UUID) -> Document:
    item = db.scalar(select(Document).where(
        Document.id == document_uuid,
        Document.tenant_id == tenant_id,
    ))
    if item is None:
        raise HTTPException(status_code=404, detail="Document not found")
    return item


@router.get("/deadlines/summary", response_model=DocumentDeadlineSummary)
def document_deadline_summary(
    principal: Principal = Depends(require_scope("documents:read")),
    db: Session = Depends(get_db),
) -> DocumentDeadlineSummary:
    tenant_id = uuid.UUID(principal.tenant_id)
    now = datetime.now(timezone.utc)
    day_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    tomorrow = day_start + timedelta(days=1)
    open_filter = Document.status != "closed"
    statement = select(
        func.count(Document.id).filter(open_filter),
        func.count(Document.id).filter(open_filter, Document.due_at < now),
        func.count(Document.id).filter(open_filter, Document.due_at >= now, Document.due_at < tomorrow),
        func.count(Document.id).filter(open_filter, Document.due_at >= now, Document.due_at <= now + timedelta(days=7)),
        func.count(Document.id).filter(open_filter, Document.due_at.is_(None)),
    ).where(Document.tenant_id == tenant_id)
    total_open, overdue, due_today, due_within_7_days, without_due_date = db.execute(statement).one()
    return DocumentDeadlineSummary(
        total_open=total_open,
        overdue=overdue,
        due_today=due_today,
        due_within_7_days=due_within_7_days,
        without_due_date=without_due_date,
    )


@router.get("", response_model=list[DocumentRead])
def list_documents(
    q: str | None = Query(default=None, max_length=200),
    document_status: str | None = Query(default=None, alias="status", pattern=r"^(registered|in_progress|waiting_reply|closed)$"),
    direction: str | None = Query(default=None, pattern=r"^(incoming|outgoing|internal)$"),
    owner_subject: str | None = Query(default=None, max_length=255),
    due_from: datetime | None = None,
    due_to: datetime | None = None,
    overdue_only: bool = False,
    limit: int = Query(default=100, ge=1, le=200),
    principal: Principal = Depends(require_scope("documents:read")),
    db: Session = Depends(get_db),
) -> list[Document]:
    tenant_id = uuid.UUID(principal.tenant_id)
    statement = select(Document).where(Document.tenant_id == tenant_id)
    if document_status:
        statement = statement.where(Document.status == document_status)
    if direction:
        statement = statement.where(Document.direction == direction)
    if owner_subject:
        statement = statement.where(Document.owner_subject == owner_subject)
    if due_from and due_to and due_from > due_to:
        raise HTTPException(status_code=422, detail="due_from must not be after due_to")
    if due_from:
        statement = statement.where(Document.due_at >= due_from)
    if due_to:
        statement = statement.where(Document.due_at <= due_to)
    if overdue_only:
        statement = statement.where(
            Document.due_at < datetime.now().astimezone(),
            Document.status != "closed",
        )
    if q and q.strip():
        term = f"%{q.strip()}%"
        statement = statement.where(or_(
            Document.document_id.ilike(term),
            Document.subject.ilike(term),
            Document.organization.ilike(term),
            Document.owner_subject.ilike(term),
        ))
    return list(db.scalars(statement.order_by(Document.created_at.desc()).limit(limit)).all())


@router.post("", response_model=DocumentRead, status_code=status.HTTP_201_CREATED)
def create_document(
    payload: DocumentCreate,
    principal: Principal = Depends(require_scope("documents:write")),
    db: Session = Depends(get_db),
) -> Document:
    tenant_id = uuid.UUID(principal.tenant_id)
    if payload.reply_to_document_id is not None:
        _document_for_tenant(db, payload.reply_to_document_id, tenant_id)
    item = Document(
        tenant_id=tenant_id,
        document_id=payload.document_id,
        reply_to_document_id=payload.reply_to_document_id,
        direction=payload.direction,
        document_type=payload.document_type,
        classification=payload.classification,
        subject=payload.subject.strip(),
        organization=payload.organization.strip() if payload.organization else None,
        owner_subject=payload.owner_subject,
        due_at=payload.due_at,
        notes=payload.notes,
        created_by=principal.subject,
        status="registered",
    )
    db.add(item)
    try:
        db.flush()
        db.add(AuditEvent(
            tenant_id=tenant_id, actor_subject=principal.subject,
            action="document.created", target_type="document", target_id=str(item.id),
        ))
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="Document number already exists in this organization") from exc
    db.refresh(item)
    return item


@router.patch("/{document_uuid}/status", response_model=DocumentRead)
def update_document_status(
    document_uuid: uuid.UUID,
    payload: DocumentStatusUpdate,
    principal: Principal = Depends(require_scope("documents:write")),
    db: Session = Depends(get_db),
) -> Document:
    tenant_id = uuid.UUID(principal.tenant_id)
    item = _document_for_tenant(db, document_uuid, tenant_id)
    if item.status == payload.status:
        return item
    item.status = payload.status
    db.add(AuditEvent(
        tenant_id=tenant_id, actor_subject=principal.subject,
        action="document.status_changed", target_type="document", target_id=str(item.id),
    ))
    db.commit()
    db.refresh(item)
    return item



@router.get("/{document_uuid}/history", response_model=list[AuditEventRead])
def document_history(
    document_uuid: uuid.UUID,
    limit: int = Query(default=100, ge=1, le=200),
    principal: Principal = Depends(require_scope("documents:read")),
    db: Session = Depends(get_db),
) -> list[AuditEvent]:
    tenant_id = uuid.UUID(principal.tenant_id)
    _document_for_tenant(db, document_uuid, tenant_id)
    statement = (
        select(AuditEvent)
        .where(
            AuditEvent.tenant_id == tenant_id,
            AuditEvent.target_type == "document",
            AuditEvent.target_id == str(document_uuid),
        )
        .order_by(AuditEvent.occurred_at.desc())
        .limit(limit)
    )
    return list(db.scalars(statement).all())



@router.patch("/{document_uuid}/owner", response_model=DocumentRead)
def update_document_owner(
    document_uuid: uuid.UUID,
    payload: DocumentOwnerUpdate,
    principal: Principal = Depends(require_scope("documents:write")),
    db: Session = Depends(get_db),
) -> Document:
    tenant_id = uuid.UUID(principal.tenant_id)
    item = _document_for_tenant(db, document_uuid, tenant_id)
    if item.owner_subject == payload.owner_subject:
        return item
    item.owner_subject = payload.owner_subject.strip() if payload.owner_subject else None
    db.add(AuditEvent(
        tenant_id=tenant_id,
        actor_subject=principal.subject,
        action="document.owner_changed",
        target_type="document",
        target_id=str(item.id),
    ))
    db.commit()
    db.refresh(item)
    return item
