import hashlib
import os
import re
import uuid
from datetime import datetime, timezone
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.document_models import (
    Document, DocumentAccessGrant, DocumentCategory, DocumentVersion, DocumentWorkflowEvent,
)
from app.document_schemas import (
    AccessGrantCreate, CategoryCreate, CategoryRead, DocumentCreate, DocumentRead,
    VersionRead, WorkflowAction, WorkflowEventRead,
)
from app.models import AuditEvent, Tenant
from app.security import Principal, require_scope
from app.settings import settings

router = APIRouter(prefix="/documents", tags=["documents"])
ALLOWED_EXTENSIONS = {".pdf", ".docx", ".xlsx", ".pptx", ".png", ".jpg", ".jpeg", ".txt"}
MAX_UPLOAD_BYTES = 20 * 1024 * 1024


def _tenant(principal: Principal) -> uuid.UUID:
    return uuid.UUID(principal.tenant_id)


def _audit(db: Session, principal: Principal, action: str, target_type: str, target_id: str) -> None:
    db.add(AuditEvent(
        tenant_id=_tenant(principal), actor_subject=principal.subject,
        action=action, target_type=target_type, target_id=str(target_id),
    ))


def _can_read(db: Session, doc: Document, principal: Principal) -> bool:
    if doc.classification == "internal":
        return "documents:read" in principal.scopes or "documents:admin" in principal.scopes
    if "documents:admin" in principal.scopes or doc.created_by == principal.subject:
        return True
    grant = db.scalar(select(DocumentAccessGrant.id).where(
        DocumentAccessGrant.tenant_id == _tenant(principal),
        DocumentAccessGrant.document_id == doc.id,
        DocumentAccessGrant.user_subject == principal.subject,
    ))
    return grant is not None


def _get_document(db: Session, document_id: uuid.UUID, principal: Principal) -> Document:
    doc = db.scalar(select(Document).where(
        Document.id == document_id, Document.tenant_id == _tenant(principal)
    ))
    if doc is None:
        raise HTTPException(status_code=404, detail="Document not found")
    if not _can_read(db, doc, principal):
        raise HTTPException(status_code=404, detail="Document not found")
    return doc


def _storage_root() -> Path:
    root = Path(settings.document_storage_path).expanduser().resolve()
    root.mkdir(parents=True, exist_ok=True, mode=0o700)
    try:
        os.chmod(root, 0o700)
    except OSError:
        pass
    return root


def _safe_storage_path(storage_key: str) -> Path:
    root = _storage_root()
    candidate = (root / storage_key).resolve()
    if root not in candidate.parents:
        raise HTTPException(status_code=500, detail="Invalid storage reference")
    return candidate


@router.post("/categories", response_model=CategoryRead, status_code=201)
def create_category(
    payload: CategoryCreate,
    principal: Principal = Depends(require_scope("documents:admin")),
    db: Session = Depends(get_db),
):
    row = DocumentCategory(tenant_id=_tenant(principal), **payload.model_dump())
    db.add(row)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="Category code already exists") from exc
    db.refresh(row)
    _audit(db, principal, "document.category_created", "document_category", row.id)
    db.commit()
    return row


@router.get("/categories", response_model=list[CategoryRead])
def list_categories(
    principal: Principal = Depends(require_scope("documents:read")),
    db: Session = Depends(get_db),
):
    return list(db.scalars(select(DocumentCategory).where(
        DocumentCategory.tenant_id == _tenant(principal),
        DocumentCategory.is_active.is_(True),
    ).order_by(DocumentCategory.name)).all())


@router.post("", response_model=DocumentRead, status_code=201)
def create_document(
    payload: DocumentCreate,
    principal: Principal = Depends(require_scope("documents:write")),
    db: Session = Depends(get_db),
):
    tenant_id = _tenant(principal)
    # Serialize number allocation per tenant on PostgreSQL.
    db.scalar(select(Tenant).where(Tenant.id == tenant_id).with_for_update())
    if payload.category_id and db.scalar(select(DocumentCategory.id).where(
        DocumentCategory.id == payload.category_id,
        DocumentCategory.tenant_id == tenant_id,
        DocumentCategory.is_active.is_(True),
    )) is None:
        raise HTTPException(status_code=422, detail="Unknown document category")
    year = datetime.now(timezone.utc).year
    prefix = f"OT-{year}-"
    last = db.scalar(select(Document.document_number).where(
        Document.tenant_id == tenant_id,
        Document.document_number.like(f"{prefix}%"),
    ).order_by(Document.document_number.desc()).limit(1))
    next_number = int(last.rsplit("-", 1)[1]) + 1 if last else 1
    number = f"{prefix}{next_number:05d}"
    row = Document(
        tenant_id=tenant_id, document_number=number, created_by=principal.subject,
        **payload.model_dump(),
    )
    db.add(row)
    db.flush()
    _audit(db, principal, "document.created", "document", row.id)
    db.commit()
    db.refresh(row)
    return row


@router.get("", response_model=list[DocumentRead])
def list_documents(
    q: str | None = Query(default=None, max_length=200),
    category_id: uuid.UUID | None = None,
    status_filter: str | None = Query(default=None, alias="status", max_length=24),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    principal: Principal = Depends(require_scope("documents:read")),
    db: Session = Depends(get_db),
):
    stmt = select(Document).where(Document.tenant_id == _tenant(principal))
    if category_id:
        stmt = stmt.where(Document.category_id == category_id)
    if status_filter:
        stmt = stmt.where(Document.status == status_filter)
    if q:
        term = f"%{q.strip()}%"
        stmt = stmt.where(or_(Document.title.ilike(term), Document.document_number.ilike(term), Document.description.ilike(term)))
    rows = db.scalars(stmt.order_by(Document.created_at.desc()).offset(offset).limit(limit)).all()
    return [row for row in rows if _can_read(db, row, principal)]


@router.get("/{document_id}", response_model=DocumentRead)
def get_document(
    document_id: uuid.UUID,
    principal: Principal = Depends(require_scope("documents:read")),
    db: Session = Depends(get_db),
):
    return _get_document(db, document_id, principal)


@router.get("/{document_id}/versions", response_model=list[VersionRead])
def list_versions(
    document_id: uuid.UUID,
    principal: Principal = Depends(require_scope("documents:read")),
    db: Session = Depends(get_db),
):
    doc = _get_document(db, document_id, principal)
    return list(db.scalars(select(DocumentVersion).where(
        DocumentVersion.tenant_id == _tenant(principal),
        DocumentVersion.document_id == doc.id,
    ).order_by(DocumentVersion.version_number.desc())).all())


@router.post("/{document_id}/versions", response_model=VersionRead, status_code=201)
async def upload_version(
    document_id: uuid.UUID,
    file: UploadFile = File(...),
    principal: Principal = Depends(require_scope("documents:write")),
    db: Session = Depends(get_db),
):
    doc = db.scalar(select(Document).where(
        Document.id == document_id, Document.tenant_id == _tenant(principal)
    ))
    if doc is None or (doc.classification != "internal" and doc.created_by != principal.subject and "documents:admin" not in principal.scopes):
        raise HTTPException(status_code=404, detail="Document not found")
    if doc.status in {"approved", "archived"}:
        raise HTTPException(status_code=409, detail="Create a new document or reopen through an authorized process")
    filename = Path(file.filename or "upload").name
    ext = Path(filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=415, detail="File type is not allowed")
    content = await file.read(MAX_UPLOAD_BYTES + 1)
    if not content or len(content) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="File is empty or exceeds 20 MB")
    media_type = (file.content_type or "application/octet-stream").split(";")[0].lower()
    version_no = doc.current_version + 1
    version_id = uuid.uuid4()
    storage_key = f"{_tenant(principal)}/{doc.id}/{version_id}{ext}"
    target = _safe_storage_path(storage_key)
    target.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    try:
        os.chmod(target.parent, 0o700)
    except OSError:
        pass
    target.write_bytes(content)
    try:
        os.chmod(target, 0o600)
    except OSError:
        pass
    row = DocumentVersion(
        id=version_id, tenant_id=_tenant(principal), document_id=doc.id,
        version_number=version_no, storage_key=storage_key, original_filename=filename[:255],
        media_type=media_type, file_size=len(content), sha256=hashlib.sha256(content).hexdigest(),
        uploaded_by=principal.subject,
    )
    doc.current_version = version_no
    db.add(row)
    db.add(DocumentWorkflowEvent(
        tenant_id=_tenant(principal), document_id=doc.id, action="version_uploaded",
        actor_subject=principal.subject, comment=f"Version {version_no}",
    ))
    _audit(db, principal, "document.version_uploaded", "document", doc.id)
    db.commit()
    db.refresh(row)
    return row


@router.get("/{document_id}/versions/{version_id}/download")
def download_version(
    document_id: uuid.UUID,
    version_id: uuid.UUID,
    principal: Principal = Depends(require_scope("documents:read")),
    db: Session = Depends(get_db),
):
    doc = _get_document(db, document_id, principal)
    version = db.scalar(select(DocumentVersion).where(
        DocumentVersion.id == version_id,
        DocumentVersion.document_id == doc.id,
        DocumentVersion.tenant_id == _tenant(principal),
    ))
    if version is None:
        raise HTTPException(status_code=404, detail="File not found")
    path = _safe_storage_path(version.storage_key)
    if not path.is_file():
        raise HTTPException(status_code=404, detail="File not found")
    _audit(db, principal, "document.file_downloaded", "document_version", version.id)
    db.commit()
    safe_name = re.sub(r"[^A-Za-z0-9._-]", "_", version.original_filename) or "document"
    return FileResponse(path, media_type="application/octet-stream", filename=safe_name)


@router.post("/{document_id}/submit", response_model=DocumentRead)
def submit_for_review(
    document_id: uuid.UUID,
    principal: Principal = Depends(require_scope("documents:write")),
    db: Session = Depends(get_db),
):
    doc = db.scalar(select(Document).where(Document.id == document_id, Document.tenant_id == _tenant(principal)))
    if doc is None or doc.created_by != principal.subject:
        raise HTTPException(status_code=404, detail="Document not found")
    if doc.current_version < 1 or doc.status not in {"draft", "changes_requested"}:
        raise HTTPException(status_code=409, detail="Document must have a file and be in draft state")
    doc.status = "in_review"
    db.add(DocumentWorkflowEvent(tenant_id=_tenant(principal), document_id=doc.id,
        action="submitted", actor_subject=principal.subject))
    _audit(db, principal, "document.submitted", "document", doc.id)
    db.commit()
    db.refresh(doc)
    return doc


@router.post("/{document_id}/workflow", response_model=DocumentRead)
def process_workflow(
    document_id: uuid.UUID,
    payload: WorkflowAction,
    principal: Principal = Depends(require_scope("documents:approve")),
    db: Session = Depends(get_db),
):
    doc = db.scalar(select(Document).where(Document.id == document_id, Document.tenant_id == _tenant(principal)))
    if doc is None or not _can_read(db, doc, principal):
        raise HTTPException(status_code=404, detail="Document not found")
    transitions = {"approve": ("in_review", "approved"), "reject": ("in_review", "rejected"),
                   "request_changes": ("in_review", "changes_requested")}
    if payload.action == "assign":
        if doc.status != "in_review" or not payload.assigned_to:
            raise HTTPException(status_code=409, detail="Assignment requires an in-review document and assignee")
    else:
        expected, target = transitions[payload.action]
        if doc.status != expected:
            raise HTTPException(status_code=409, detail="Invalid document status transition")
        doc.status = target
    db.add(DocumentWorkflowEvent(
        tenant_id=_tenant(principal), document_id=doc.id, action=payload.action,
        actor_subject=principal.subject, assigned_to=payload.assigned_to,
        comment=payload.comment, due_at=payload.due_at,
    ))
    _audit(db, principal, f"document.{payload.action}", "document", doc.id)
    db.commit()
    db.refresh(doc)
    return doc


@router.post("/{document_id}/access-grants", status_code=201)
def grant_document_access(
    document_id: uuid.UUID,
    payload: AccessGrantCreate,
    principal: Principal = Depends(require_scope("documents:admin")),
    db: Session = Depends(get_db),
):
    doc = db.scalar(select(Document).where(Document.id == document_id, Document.tenant_id == _tenant(principal)))
    if doc is None or doc.classification == "internal":
        raise HTTPException(status_code=404, detail="Document not found")
    row = DocumentAccessGrant(
        tenant_id=_tenant(principal), document_id=doc.id,
        user_subject=payload.user_subject, granted_by=principal.subject,
    )
    db.add(row)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="Access already granted") from exc
    _audit(db, principal, "document.access_granted", "document", doc.id)
    db.commit()
    return {"status": "granted"}


@router.get("/{document_id}/workflow-history", response_model=list[WorkflowEventRead])
def workflow_history(
    document_id: uuid.UUID,
    principal: Principal = Depends(require_scope("documents:read")),
    db: Session = Depends(get_db),
):
    doc = _get_document(db, document_id, principal)
    return list(db.scalars(select(DocumentWorkflowEvent).where(
        DocumentWorkflowEvent.tenant_id == _tenant(principal),
        DocumentWorkflowEvent.document_id == doc.id,
    ).order_by(DocumentWorkflowEvent.created_at.asc())).all())


@router.get("/alerts/retention-due", response_model=list[DocumentRead])
def retention_due(
    days: int = Query(default=30, ge=0, le=365),
    principal: Principal = Depends(require_scope("documents:admin")),
    db: Session = Depends(get_db),
):
    now = datetime.now(timezone.utc)
    cutoff = now.replace(hour=23, minute=59, second=59, microsecond=999999)
    from datetime import timedelta
    cutoff = cutoff + timedelta(days=days)
    rows = db.scalars(select(Document).where(
        Document.tenant_id == _tenant(principal),
        Document.retention_until.is_not(None),
        Document.retention_until <= cutoff,
        Document.status != "archived",
    ).order_by(Document.retention_until.asc()).limit(200)).all()
    return [row for row in rows if _can_read(db, row, principal)]


@router.post("/{document_id}/archive", response_model=DocumentRead)
def archive_document(
    document_id: uuid.UUID,
    principal: Principal = Depends(require_scope("documents:admin")),
    db: Session = Depends(get_db),
):
    doc = db.scalar(select(Document).where(Document.id == document_id, Document.tenant_id == _tenant(principal)))
    if doc is None:
        raise HTTPException(status_code=404, detail="Document not found")
    doc.status = "archived"
    doc.archived_at = datetime.now(timezone.utc)
    db.add(DocumentWorkflowEvent(tenant_id=_tenant(principal), document_id=doc.id,
        action="archived", actor_subject=principal.subject))
    _audit(db, principal, "document.archived", "document", doc.id)
    db.commit()
    db.refresh(doc)
    return doc
