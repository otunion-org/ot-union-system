import re
import uuid
from datetime import datetime, timezone
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy import func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.private_storage import resolve_private_file, store_pdf
from app.settings import settings
from app.models import AuditEvent, DocumentAssignment, DocumentAttachment, DocumentRecord, DocumentVersion
from app.schemas import (
    DocumentAssignmentCreate, DocumentAssignmentRead, DocumentAssignmentStatusUpdate,
    DocumentAttachmentRead, DocumentCreate, DocumentRead, DocumentStatusUpdate, DocumentVersionRead,
)
from app.security import Principal, require_scope

router = APIRouter(prefix="/documents", tags=["documents"])


def _document_for_tenant(db: Session, document_id: uuid.UUID, tenant_id: uuid.UUID) -> DocumentRecord:
    document = db.scalar(select(DocumentRecord).where(
        DocumentRecord.id == document_id,
        DocumentRecord.tenant_id == tenant_id,
    ))
    if document is None:
        raise HTTPException(status_code=404, detail="Document not found")
    return document


def _audit(db: Session, tenant_id: uuid.UUID, actor: str, action: str, document_id: uuid.UUID) -> None:
    db.add(AuditEvent(
        tenant_id=tenant_id, actor_subject=actor, action=action,
        target_type="document", target_id=str(document_id),
    ))




def _add_document_version(db: Session, document: DocumentRecord, actor: str, change_note: str | None) -> DocumentVersion:
    current = db.scalar(select(func.max(DocumentVersion.version_number)).where(DocumentVersion.tenant_id == document.tenant_id, DocumentVersion.document_id == document.id)) or 0
    version = DocumentVersion(tenant_id=document.tenant_id, document_id=document.id, version_number=current + 1, title=document.title, status=document.status, summary=document.summary, changed_by=actor, change_note=change_note)
    db.add(version)
    return version

@router.get("", response_model=list[DocumentRead])
def list_documents(
    q: str | None = Query(default=None, max_length=120),
    document_status: str | None = Query(default=None, alias="status", max_length=32),
    limit: int = Query(default=50, ge=1, le=200),
    principal: Principal = Depends(require_scope("documents:read")),
    db: Session = Depends(get_db),
) -> list[DocumentRecord]:
    tenant_id = uuid.UUID(principal.tenant_id)
    statement = select(DocumentRecord).where(DocumentRecord.tenant_id == tenant_id)
    if document_status:
        statement = statement.where(DocumentRecord.status == document_status)
    if q and q.strip():
        term = f"%{q.strip()}%"
        statement = statement.where(or_(
            DocumentRecord.document_number.ilike(term),
            DocumentRecord.title.ilike(term),
            DocumentRecord.counterparty.ilike(term),
        ))
    return list(db.scalars(statement.order_by(DocumentRecord.created_at.desc()).limit(limit)).all())


@router.get("/{document_id}", response_model=DocumentRead)
def get_document(
    document_id: uuid.UUID,
    principal: Principal = Depends(require_scope("documents:read")),
    db: Session = Depends(get_db),
) -> DocumentRecord:
    return _document_for_tenant(db, document_id, uuid.UUID(principal.tenant_id))


@router.post("", response_model=DocumentRead, status_code=status.HTTP_201_CREATED)
def create_document(
    payload: DocumentCreate,
    principal: Principal = Depends(require_scope("documents:write")),
    db: Session = Depends(get_db),
) -> DocumentRecord:
    tenant_id = uuid.UUID(principal.tenant_id)
    # Temporary collision-resistant ID. Sequential numbering needs a DB counter
    # and an approved official register-numbering policy before production.
    year = datetime.now(timezone.utc).strftime("%Y")
    record = DocumentRecord(
        tenant_id=tenant_id,
        document_number=f"OT-{year}-{uuid.uuid4().hex[:8].upper()}",
        document_type=payload.document_type,
        title=payload.title.strip(),
        counterparty=payload.counterparty,
        document_date=payload.document_date,
        responsible_unit=payload.responsible_unit,
        due_date=payload.due_date,
        summary=payload.summary,
        status="registered",
        created_by=principal.subject,
    )
    db.add(record)
    try:
        db.flush()
        _add_document_version(db, record, principal.subject, "Анхны бүртгэл")
        _audit(db, tenant_id, principal.subject, "document.created", record.id)
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="Document register number conflict") from exc
    db.refresh(record)
    return record


@router.patch("/{document_id}/status", response_model=DocumentRead)
def update_document_status(
    document_id: uuid.UUID,
    payload: DocumentStatusUpdate,
    principal: Principal = Depends(require_scope("documents:write")),
    db: Session = Depends(get_db),
) -> DocumentRecord:
    tenant_id = uuid.UUID(principal.tenant_id)
    record = _document_for_tenant(db, document_id, tenant_id)
    if record.status == payload.status:
        return record
    previous_status = record.status
    record.status = payload.status
    record.updated_at = datetime.now(timezone.utc)
    _add_document_version(db, record, principal.subject, f"Төлөв өөрчилсөн: {previous_status} -> {payload.status}")
    _audit(db, tenant_id, principal.subject, "document.status_changed", record.id)
    db.commit()
    db.refresh(record)
    return record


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
    db.flush()
    _audit(db, tenant_id, principal.subject, "document.assigned", document.id)
    db.commit()
    db.refresh(assignment)
    return assignment


@router.patch("/assignments/{assignment_id}/status", response_model=DocumentAssignmentRead)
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
    if assignment.status != payload.status:
        assignment.status = payload.status
        _audit(db, tenant_id, principal.subject, "document.assignment_status_changed", assignment.document_id)
        db.commit()
        db.refresh(assignment)
    return assignment


@router.get("/{document_id}/versions", response_model=list[DocumentVersionRead])
def list_document_versions(document_id: uuid.UUID, principal: Principal = Depends(require_scope("documents:read")), db: Session = Depends(get_db)) -> list[DocumentVersion]:
    tenant_id = uuid.UUID(principal.tenant_id)
    _document_for_tenant(db, document_id, tenant_id)
    return list(db.scalars(select(DocumentVersion).where(DocumentVersion.document_id == document_id, DocumentVersion.tenant_id == tenant_id).order_by(DocumentVersion.version_number.desc()).limit(100)).all())


@router.get("/{document_id}/attachments", response_model=list[DocumentAttachmentRead])
def list_document_attachments(
    document_id: uuid.UUID,
    principal: Principal = Depends(require_scope("documents:attachments:read")),
    db: Session = Depends(get_db),
) -> list[DocumentAttachment]:
    tenant_id = uuid.UUID(principal.tenant_id)
    _document_for_tenant(db, document_id, tenant_id)
    return list(db.scalars(
        select(DocumentAttachment)
        .where(
            DocumentAttachment.document_id == document_id,
            DocumentAttachment.tenant_id == tenant_id,
        )
        .order_by(DocumentAttachment.created_at.desc())
        .limit(100)
    ).all())


@router.post(
    "/{document_id}/attachments",
    response_model=DocumentAttachmentRead,
    status_code=status.HTTP_201_CREATED,
)
def upload_document_attachment(
    document_id: uuid.UUID,
    file: UploadFile = File(...),
    principal: Principal = Depends(require_scope("documents:attachments:write")),
    db: Session = Depends(get_db),
) -> DocumentAttachment:
    tenant_id = uuid.UUID(principal.tenant_id)
    document = _document_for_tenant(db, document_id, tenant_id)
    if not settings.document_storage_root:
        raise HTTPException(status_code=503, detail="Private document storage is not configured")
    if file.content_type != "application/pdf":
        raise HTTPException(status_code=415, detail="Only PDF attachments are accepted")
    if file.size is not None and file.size > settings.document_upload_max_bytes:
        raise HTTPException(status_code=413, detail="File exceeds the upload limit")
    raw_name = Path((file.filename or "attachment.pdf").replace("\\", "/")).name
    safe_name = re.sub(r"[\x00-\x1f\x7f/\\]", "_", raw_name).strip(" .")[:180]
    if not safe_name:
        safe_name = "attachment.pdf"
    storage_key, byte_size, digest = store_pdf(
        file.file,
        settings.document_storage_root,
        settings.document_upload_max_bytes,
    )
    attachment = DocumentAttachment(
        tenant_id=tenant_id,
        document_id=document.id,
        storage_key=storage_key,
        original_filename=safe_name,
        media_type="application/pdf",
        byte_size=byte_size,
        sha256=digest,
        uploaded_by=principal.subject,
    )
    try:
        db.add(attachment)
        db.flush()
        _audit(db, tenant_id, principal.subject, "document.attachment_uploaded", document.id)
        db.commit()
        db.refresh(attachment)
        return attachment
    except Exception:
        db.rollback()
        stored_path = Path(settings.document_storage_root).expanduser().resolve() / storage_key
        try:
            stored_path.unlink()
        except FileNotFoundError:
            pass
        raise


@router.get("/{document_id}/attachments/{attachment_id}/download")
def download_document_attachment(
    document_id: uuid.UUID,
    attachment_id: uuid.UUID,
    principal: Principal = Depends(require_scope("documents:attachments:read")),
    db: Session = Depends(get_db),
) -> FileResponse:
    tenant_id = uuid.UUID(principal.tenant_id)
    _document_for_tenant(db, document_id, tenant_id)
    attachment = db.scalar(select(DocumentAttachment).where(
        DocumentAttachment.id == attachment_id,
        DocumentAttachment.document_id == document_id,
        DocumentAttachment.tenant_id == tenant_id,
    ))
    if attachment is None:
        raise HTTPException(status_code=404, detail="Attachment not found")
    if not settings.document_storage_root:
        raise HTTPException(status_code=503, detail="Private document storage is not configured")
    stored_path = resolve_private_file(settings.document_storage_root, attachment.storage_key)
    return FileResponse(
        path=stored_path,
        media_type="application/octet-stream",
        filename=attachment.original_filename,
        headers={
            "X-Content-Type-Options": "nosniff",
            "Cache-Control": "private, no-store",
        },
    )
