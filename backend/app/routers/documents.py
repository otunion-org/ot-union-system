import uuid
from datetime import timedelta

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile, status
from fastapi.responses import StreamingResponse
from sqlalchemy import func, or_, select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.dialects.sqlite import insert as sqlite_insert
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.document_ingestion import DocumentIngestionService, InvalidDocument
from app.malware import MalwareDetected, MalwareScanUnavailable, get_malware_scanner
from app.models import AuditEvent, DocumentAssignment, DocumentNumberSequence, DocumentRecord, DocumentVersion, utc_now
from app.schemas import (DocumentAssignmentCreate, DocumentAssignmentRead, DocumentAssignmentStatusUpdate, DocumentCreate, DocumentDashboardSummary, DocumentDueItem, DocumentRead, DocumentStatusUpdate, DocumentVersionCreate, DocumentVersionRead)
from app.security import Principal, require_scope
from app.storage import StorageNotConfigured, get_document_storage
from app.settings import settings

router = APIRouter(prefix="/documents", tags=["documents"])


def _document_series(direction: str, document_type: str) -> str:
    """Return the proposed union document series code."""
    if direction == "incoming":
        return "ИР"
    if direction == "outgoing":
        return "ЯВ"
    if document_type == "minutes":
        return "ХТ"
    if document_type == "decision":
        return "ТГ"
    return "ДОТ"


def _allocate_document_number(
    db: Session, tenant_id: uuid.UUID, year: int, series: str
) -> str:
    """Atomically allocate a number inside the document creation transaction."""
    dialect = db.get_bind().dialect.name
    values = {
        "id": uuid.uuid4(),
        "tenant_id": tenant_id,
        "document_year": year,
        "series_code": series,
        "last_value": 1,
    }
    if dialect == "postgresql":
        statement = pg_insert(DocumentNumberSequence).values(**values)
    elif dialect == "sqlite":
        statement = sqlite_insert(DocumentNumberSequence).values(**values)
    else:
        raise HTTPException(
            status_code=503,
            detail="Automatic document numbering is not supported by this database",
        )
    statement = statement.on_conflict_do_update(
        index_elements=["tenant_id", "document_year", "series_code"],
        set_={"last_value": DocumentNumberSequence.last_value + 1},
    ).returning(DocumentNumberSequence.last_value)
    sequence = db.scalar(statement)
    return f"ҮЭХ/{series}-{year}/{sequence:04d}"


def _document_for_tenant(db: Session, document_id: uuid.UUID, tenant_id: uuid.UUID) -> DocumentRecord:
    document = db.scalar(select(DocumentRecord).where(
        DocumentRecord.id == document_id,
        DocumentRecord.tenant_id == tenant_id,
    ))
    if document is None:
        raise HTTPException(status_code=404, detail="Document not found")
    return document


@router.get("", response_model=list[DocumentRead])
def list_documents(
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    q: str | None = Query(default=None, min_length=1, max_length=120),
    direction: str | None = Query(default=None, pattern=r"^(incoming|outgoing|internal)$"),
    category_code: str | None = Query(default=None, pattern=r"^(GOV|COR|CBA|MTG|LEG|HSE|FIN|MEM|EVD|MED|TMP)$"),
    document_status: str | None = Query(default=None, alias="status", pattern=r"^(draft|registered|in_review|assigned|responded|closed|archived)$"),
    principal: Principal = Depends(require_scope("documents:read")),
    db: Session = Depends(get_db),
) -> list[DocumentRecord]:
    tenant_id = uuid.UUID(principal.tenant_id)
    statement = select(DocumentRecord).where(DocumentRecord.tenant_id == tenant_id)
    term = q.strip() if q is not None else ""
    if term:
        pattern = f"%{term}%"
        statement = statement.where(or_(
            DocumentRecord.title.ilike(pattern),
            DocumentRecord.document_number.ilike(pattern),
            DocumentRecord.counterparty.ilike(pattern),
            DocumentRecord.summary.ilike(pattern),
        ))
    if direction:
        statement = statement.where(DocumentRecord.direction == direction)
    if category_code:
        statement = statement.where(DocumentRecord.category_code == category_code)
    if document_status:
        statement = statement.where(DocumentRecord.status == document_status)
    return list(db.scalars(
        statement.order_by(DocumentRecord.updated_at.desc()).offset(offset).limit(limit)
    ).all())


@router.post("", response_model=DocumentRead, status_code=status.HTTP_201_CREATED)
def create_document(
    payload: DocumentCreate,
    principal: Principal = Depends(require_scope("documents:write")),
    db: Session = Depends(get_db),
) -> DocumentRecord:
    tenant_id = uuid.UUID(principal.tenant_id)
    number_date = (
        payload.document_date
        or (payload.received_at.date() if payload.received_at else None)
        or (payload.sent_at.date() if payload.sent_at else None)
        or utc_now().date()
    )
    document_number = payload.document_number or _allocate_document_number(
        db, tenant_id, number_date.year,
        _document_series(payload.direction, payload.document_type),
    )
    document = DocumentRecord(
        tenant_id=tenant_id,
        document_number=document_number,
        title=payload.title,
        direction=payload.direction,
        document_type=payload.document_type,
        category_code=payload.category_code,
        counterparty=payload.counterparty,
        document_date=payload.document_date,
        received_at=payload.received_at,
        sent_at=payload.sent_at,
        responsible_unit=payload.responsible_unit,
        due_date=payload.due_date,
        summary=payload.summary,
        classification=payload.classification,
        status="draft",
        created_by=principal.subject,
    )
    db.add(document)
    try:
        db.flush()
        db.add(DocumentVersion(
            tenant_id=tenant_id, document_id=document.id, version_number=1,
            change_note="Анхны бүртгэл", created_by=principal.subject,
        ))
        db.add(AuditEvent(
            tenant_id=tenant_id, actor_subject=principal.subject,
            action="document.created", target_type="document", target_id=str(document.id),
        ))
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="Document number already exists") from exc
    db.refresh(document)
    return document


@router.get("/{document_id}/versions", response_model=list[DocumentVersionRead])
def list_document_versions(
    document_id: uuid.UUID,
    principal: Principal = Depends(require_scope("documents:read")),
    db: Session = Depends(get_db),
) -> list[DocumentVersion]:
    tenant_id = uuid.UUID(principal.tenant_id)
    _document_for_tenant(db, document_id, tenant_id)
    return list(db.scalars(
        select(DocumentVersion).where(
            DocumentVersion.document_id == document_id,
            DocumentVersion.tenant_id == tenant_id,
        ).order_by(DocumentVersion.version_number.desc())
    ).all())


@router.post("/{document_id}/versions", response_model=DocumentVersionRead, status_code=status.HTTP_201_CREATED)
def add_document_version(
    document_id: uuid.UUID,
    payload: DocumentVersionCreate,
    principal: Principal = Depends(require_scope("documents:write")),
    db: Session = Depends(get_db),
) -> DocumentVersion:
    tenant_id = uuid.UUID(principal.tenant_id)
    document = _document_for_tenant(db, document_id, tenant_id)
    latest = db.scalar(select(func.max(DocumentVersion.version_number)).where(
        DocumentVersion.document_id == document_id,
        DocumentVersion.tenant_id == tenant_id,
    )) or 0
    version = DocumentVersion(
        tenant_id=tenant_id, document_id=document.id, version_number=latest + 1,
        change_note=payload.change_note, created_by=principal.subject,
    )
    db.add(version)
    document.updated_at = utc_now()
    db.add(AuditEvent(
        tenant_id=tenant_id, actor_subject=principal.subject,
        action="document.version_added", target_type="document", target_id=str(document.id),
    ))
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="A document version was added concurrently; retry the request") from exc
    db.refresh(version)
    return version


@router.post(
    "/{document_id}/files",
    response_model=DocumentVersionRead,
    status_code=status.HTTP_201_CREATED,
)
def upload_document_pdf(
    document_id: uuid.UUID,
    file: UploadFile = File(...),
    change_note: str = Form(min_length=1, max_length=500),
    principal: Principal = Depends(require_scope("documents:write")),
    db: Session = Depends(get_db),
) -> DocumentVersion:
    """Upload a PDF into quarantine, scan it, and persist only a clean version."""
    tenant_id = uuid.UUID(principal.tenant_id)
    document = _document_for_tenant(db, document_id, tenant_id)

    filename = (file.filename or "").strip()
    if not filename.lower().endswith(".pdf") or file.content_type != "application/pdf":
        raise HTTPException(status_code=415, detail="Only PDF uploads are accepted")
    # Reject non-PDF payloads before requiring storage or scanner infrastructure.
    if file.file.read(5) != b"%PDF-":
        raise HTTPException(status_code=415, detail="Only valid PDF documents are accepted")
    file.file.seek(0)

    try:
        storage = get_document_storage()
        scanner = get_malware_scanner()
        service = DocumentIngestionService(
            storage=storage,
            scanner=scanner,
            max_bytes=settings.document_storage_max_bytes,
        )
        stored = service.ingest_pdf(file.file)
    except InvalidDocument as exc:
        raise HTTPException(status_code=415, detail=str(exc)) from exc
    except MalwareDetected as exc:
        raise HTTPException(status_code=422, detail="Document failed malware scanning") from exc
    except (MalwareScanUnavailable, StorageNotConfigured) as exc:
        raise HTTPException(status_code=503, detail="Secure document ingestion is unavailable") from exc
    except ValueError as exc:
        if "size limit" in str(exc).lower():
            raise HTTPException(status_code=413, detail="Document exceeds configured size limit") from exc
        raise

    latest = db.scalar(select(func.max(DocumentVersion.version_number)).where(
        DocumentVersion.document_id == document_id,
        DocumentVersion.tenant_id == tenant_id,
    )) or 0
    version = DocumentVersion(
        tenant_id=tenant_id,
        document_id=document.id,
        version_number=latest + 1,
        change_note=change_note,
        file_object_key=stored.object_key,
        checksum_sha256=stored.checksum_sha256,
        created_by=principal.subject,
    )
    document.updated_at = utc_now()
    db.add(version)
    db.add(AuditEvent(
        tenant_id=tenant_id,
        actor_subject=principal.subject,
        action="document.file_uploaded",
        target_type="document",
        target_id=str(document.id),
    ))
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        storage.delete(stored.object_key)
        raise HTTPException(
            status_code=409,
            detail="A document version was added concurrently; retry the request",
        ) from exc
    except Exception:
        db.rollback()
        storage.delete(stored.object_key)
        raise

    db.refresh(version)
    return version


@router.get("/dashboard/summary", response_model=DocumentDashboardSummary)
def document_dashboard_summary(
    principal: Principal = Depends(require_scope("documents:read")),
    db: Session = Depends(get_db),
) -> DocumentDashboardSummary:
    """Return tenant-scoped workload counts for the document dashboard."""
    tenant_id = uuid.UUID(principal.tenant_id)
    today = utc_now().date()
    due_soon_limit = today + timedelta(days=7)

    document_scope = DocumentRecord.tenant_id == tenant_id
    active_document_scope = (
        document_scope,
        DocumentRecord.status.notin_({"closed", "archived"}),
    )
    assignment_scope = (
        DocumentAssignment.tenant_id == tenant_id,
        DocumentAssignment.status.in_({"open", "in_progress"}),
    )

    total_documents = db.scalar(
        select(func.count()).select_from(DocumentRecord).where(document_scope)
    ) or 0
    overdue_documents = db.scalar(
        select(func.count()).select_from(DocumentRecord).where(
            *active_document_scope,
            DocumentRecord.due_date.is_not(None),
            DocumentRecord.due_date < today,
        )
    ) or 0
    due_soon_documents = db.scalar(
        select(func.count()).select_from(DocumentRecord).where(
            *active_document_scope,
            DocumentRecord.due_date >= today,
            DocumentRecord.due_date <= due_soon_limit,
        )
    ) or 0
    open_assignments = db.scalar(
        select(func.count()).select_from(DocumentAssignment).where(*assignment_scope)
    ) or 0
    overdue_assignments = db.scalar(
        select(func.count()).select_from(DocumentAssignment).where(
            *assignment_scope,
            DocumentAssignment.due_date.is_not(None),
            DocumentAssignment.due_date < today,
        )
    ) or 0

    status_rows = db.execute(
        select(DocumentRecord.status, func.count())
        .where(document_scope)
        .group_by(DocumentRecord.status)
    ).all()
    category_rows = db.execute(
        select(DocumentRecord.category_code, func.count())
        .where(document_scope)
        .group_by(DocumentRecord.category_code)
    ).all()

    return DocumentDashboardSummary(
        as_of=today,
        total_documents=total_documents,
        overdue_documents=overdue_documents,
        due_soon_documents=due_soon_documents,
        open_assignments=open_assignments,
        overdue_assignments=overdue_assignments,
        documents_by_status={key: count for key, count in status_rows},
        documents_by_category={key: count for key, count in category_rows},
    )


@router.get("/dashboard/due-items", response_model=list[DocumentDueItem])
def document_dashboard_due_items(
    days: int = Query(default=7, ge=0, le=90),
    limit: int = Query(default=100, ge=1, le=200),
    include_overdue: bool = Query(default=True),
    principal: Principal = Depends(require_scope("documents:read")),
    db: Session = Depends(get_db),
) -> list[DocumentDueItem]:
    """Return a unified tenant-scoped queue of document and assignment deadlines."""
    tenant_id = uuid.UUID(principal.tenant_id)
    today = utc_now().date()
    upper_date = today + timedelta(days=days)
    lower_filter = [] if include_overdue else [DocumentRecord.due_date >= today]

    document_statement = select(DocumentRecord).where(
        DocumentRecord.tenant_id == tenant_id,
        DocumentRecord.status.notin_({"closed", "archived"}),
        DocumentRecord.due_date.is_not(None),
        DocumentRecord.due_date <= upper_date,
        *lower_filter,
    ).order_by(DocumentRecord.due_date.asc()).limit(limit)
    document_rows = list(db.scalars(document_statement).all())

    assignment_filters = [
        DocumentAssignment.tenant_id == tenant_id,
        DocumentAssignment.status.in_({"open", "in_progress"}),
        DocumentAssignment.due_date.is_not(None),
        DocumentAssignment.due_date <= upper_date,
    ]
    if not include_overdue:
        assignment_filters.append(DocumentAssignment.due_date >= today)

    assignment_rows = db.execute(
        select(DocumentAssignment, DocumentRecord)
        .join(
            DocumentRecord,
            (DocumentRecord.id == DocumentAssignment.document_id)
            & (DocumentRecord.tenant_id == DocumentAssignment.tenant_id),
        )
        .where(*assignment_filters)
        .order_by(DocumentAssignment.due_date.asc())
        .limit(limit)
    ).all()

    items = [
        DocumentDueItem(
            item_type="document",
            due_date=document.due_date,
            days_until_due=(document.due_date - today).days,
            document_id=document.id,
            document_number=document.document_number,
            title=document.title,
            document_status=document.status,
            responsible_unit=document.responsible_unit,
        )
        for document in document_rows
    ]
    items.extend(
        DocumentDueItem(
            item_type="assignment",
            due_date=assignment.due_date,
            days_until_due=(assignment.due_date - today).days,
            document_id=document.id,
            document_number=document.document_number,
            title=document.title,
            document_status=document.status,
            assignment_id=assignment.id,
            assignee_subject=assignment.assignee_subject,
            responsible_unit=assignment.responsible_unit or document.responsible_unit,
            assignment_status=assignment.status,
        )
        for assignment, document in assignment_rows
    )
    items.sort(key=lambda item: (item.due_date, item.item_type, item.document_number))
    return items[:limit]


@router.get("/{document_id}", response_model=DocumentRead)
def get_document(
    document_id: uuid.UUID,
    principal: Principal = Depends(require_scope("documents:read")),
    db: Session = Depends(get_db),
) -> DocumentRecord:
    return _document_for_tenant(db, document_id, uuid.UUID(principal.tenant_id))


@router.patch("/{document_id}/status", response_model=DocumentRead)
def update_document_status(
    document_id: uuid.UUID,
    payload: DocumentStatusUpdate,
    principal: Principal = Depends(require_scope("documents:write")),
    db: Session = Depends(get_db),
) -> DocumentRecord:
    tenant_id = uuid.UUID(principal.tenant_id)
    document = _document_for_tenant(db, document_id, tenant_id)
    allowed = {
        "draft": {"registered"},
        "registered": {"in_review", "assigned", "closed"},
        "in_review": {"assigned", "responded", "closed"},
        "assigned": {"in_review", "responded", "closed"},
        "responded": {"in_review", "closed"},
        "closed": {"archived"},
        "archived": set(),
    }
    if payload.status == document.status:
        return document
    if payload.status not in allowed.get(document.status, set()):
        raise HTTPException(
            status_code=409,
            detail=f"Invalid document status transition: {document.status} -> {payload.status}",
        )
    previous = document.status
    document.status = payload.status
    document.updated_at = utc_now()
    db.add(AuditEvent(
        tenant_id=tenant_id,
        actor_subject=principal.subject,
        action="document.status_changed",
        target_type="document",
        target_id=str(document.id),
    ))
    db.commit()
    db.refresh(document)
    return document


@router.get("/{document_id}/assignments", response_model=list[DocumentAssignmentRead])
def list_document_assignments(
    document_id: uuid.UUID,
    principal: Principal = Depends(require_scope("documents:read")),
    db: Session = Depends(get_db),
) -> list[DocumentAssignment]:
    tenant_id = uuid.UUID(principal.tenant_id)
    _document_for_tenant(db, document_id, tenant_id)
    return list(db.scalars(
        select(DocumentAssignment)
        .where(
            DocumentAssignment.document_id == document_id,
            DocumentAssignment.tenant_id == tenant_id,
        )
        .order_by(DocumentAssignment.created_at.desc())
        .limit(100)
    ).all())


@router.post(
    "/{document_id}/assignments",
    response_model=DocumentAssignmentRead,
    status_code=status.HTTP_201_CREATED,
)
def create_document_assignment(
    document_id: uuid.UUID,
    payload: DocumentAssignmentCreate,
    principal: Principal = Depends(require_scope("documents:assign")),
    db: Session = Depends(get_db),
) -> DocumentAssignment:
    tenant_id = uuid.UUID(principal.tenant_id)
    document = _document_for_tenant(db, document_id, tenant_id)
    if document.status in {"closed", "archived"}:
        raise HTTPException(status_code=409, detail="Closed or archived documents cannot be assigned")
    assignment = DocumentAssignment(
        tenant_id=tenant_id,
        document_id=document.id,
        assignee_subject=payload.assignee_subject.strip(),
        assigned_by=principal.subject,
        responsible_unit=payload.responsible_unit,
        due_date=payload.due_date,
        note=payload.note,
        status="open",
    )
    db.add(assignment)
    if document.status in {"registered", "in_review"}:
        document.status = "assigned"
        document.updated_at = utc_now()
    db.add(AuditEvent(
        tenant_id=tenant_id,
        actor_subject=principal.subject,
        action="document.assigned",
        target_type="document",
        target_id=str(document.id),
    ))
    db.commit()
    db.refresh(assignment)
    return assignment


@router.patch(
    "/assignments/{assignment_id}/status",
    response_model=DocumentAssignmentRead,
)
def update_document_assignment_status(
    assignment_id: uuid.UUID,
    payload: DocumentAssignmentStatusUpdate,
    principal: Principal = Depends(require_scope("documents:assign")),
    db: Session = Depends(get_db),
) -> DocumentAssignment:
    tenant_id = uuid.UUID(principal.tenant_id)
    assignment = db.scalar(select(DocumentAssignment).where(
        DocumentAssignment.id == assignment_id,
        DocumentAssignment.tenant_id == tenant_id,
    ))
    if assignment is None:
        raise HTTPException(status_code=404, detail="Document assignment not found")
    allowed = {
        "open": {"in_progress", "completed", "cancelled"},
        "in_progress": {"open", "completed", "cancelled"},
        "completed": set(),
        "cancelled": set(),
    }
    if payload.status == assignment.status:
        return assignment
    if payload.status not in allowed.get(assignment.status, set()):
        raise HTTPException(
            status_code=409,
            detail=f"Invalid assignment status transition: {assignment.status} -> {payload.status}",
        )
    assignment.status = payload.status
    assignment.updated_at = utc_now()
    db.add(AuditEvent(
        tenant_id=tenant_id,
        actor_subject=principal.subject,
        action="document.assignment_status_changed",
        target_type="document",
        target_id=str(assignment.document_id),
    ))
    db.commit()
    db.refresh(assignment)
    return assignment



@router.get("/{document_id}/versions/{version_id}/download")
def download_document_version(
    document_id: uuid.UUID,
    version_id: uuid.UUID,
    principal: Principal = Depends(require_scope("documents:read")),
    db: Session = Depends(get_db),
):
    """Stream a clean PDF only after tenant and version ownership checks."""
    tenant_id = uuid.UUID(principal.tenant_id)
    document = _document_for_tenant(db, document_id, tenant_id)
    version = db.scalar(select(DocumentVersion).where(
        DocumentVersion.id == version_id,
        DocumentVersion.document_id == document_id,
        DocumentVersion.tenant_id == tenant_id,
    ))
    if version is None or not version.file_object_key:
        raise HTTPException(status_code=404, detail="Document file not found")
    if not version.file_object_key.startswith("clean/"):
        raise HTTPException(status_code=404, detail="Document file is not available")

    try:
        storage = get_document_storage()
        stream = storage.open(version.file_object_key)
    except (StorageNotConfigured, MalwareScanUnavailable) as exc:
        raise HTTPException(status_code=503, detail="Private document storage is unavailable") from exc
    except (FileNotFoundError, ValueError) as exc:
        raise HTTPException(status_code=404, detail="Document file not found") from exc

    db.add(AuditEvent(
        tenant_id=tenant_id,
        actor_subject=principal.subject,
        action="document.file_downloaded",
        target_type="document",
        target_id=str(document_id),
    ))
    try:
        db.commit()
    except Exception:
        stream.close()
        raise

    def content_stream():
        try:
            while True:
                chunk = stream.read(64 * 1024)
                if not chunk:
                    break
                yield chunk
        finally:
            stream.close()

    filename = f"ot-union-document-v{version.version_number}.pdf"
    return StreamingResponse(
        content_stream(),
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"',
            "X-Content-Type-Options": "nosniff",
            "Cache-Control": "private, no-store",
        },
    )
