import uuid
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import StreamingResponse
from urllib.parse import quote

from app.storage import LocalPrivateStorage
from sqlalchemy import func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import AuditEvent, Document, DocumentPermission, DocumentVersion
from app.schemas import AuditEventRead, DocumentCreate, DocumentDeadlineSummary, DocumentOwnerUpdate, DocumentRead, DocumentStatusUpdate, DocumentPermissionCreate, DocumentPermissionRead, DocumentVersionRead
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


def _require_document_permission(
    db: Session,
    document_uuid: uuid.UUID,
    tenant_id: uuid.UUID,
    subject: str,
    permission: str,
) -> None:
    """Require a non-revoked, non-expired explicit document grant.

    Callers must first establish tenant ownership with _document_for_tenant
    and must still pass the endpoint's OAuth scope dependency.
    """
    if permission not in {"read", "write", "approve", "download"}:
        raise ValueError("Unsupported document permission")
    now = datetime.now(timezone.utc)
    grant = db.scalar(
        select(DocumentPermission.id).where(
            DocumentPermission.tenant_id == tenant_id,
            DocumentPermission.document_id == document_uuid,
            DocumentPermission.subject == subject,
            DocumentPermission.permission == permission,
            DocumentPermission.revoked_at.is_(None),
            or_(
                DocumentPermission.expires_at.is_(None),
                DocumentPermission.expires_at > now,
            ),
        ).limit(1)
    )
    if grant is None:
        raise HTTPException(status_code=403, detail="Document permission required")




def _visible_document_filter(principal: Principal):
    """Limit document reads to subjects with an active, non-revoked read grant.

    Creators receive an explicit read grant at creation time. Keeping this
    filter aligned with _require_document_permission ensures revoking that
    grant also removes the document from list and deadline-summary results.
    """
    tenant_id = uuid.UUID(principal.tenant_id)
    return select(DocumentPermission.id).where(
        DocumentPermission.tenant_id == tenant_id,
        DocumentPermission.document_id == Document.id,
        DocumentPermission.subject == principal.subject,
        DocumentPermission.permission == "read",
        DocumentPermission.revoked_at.is_(None),
        or_(
            DocumentPermission.expires_at.is_(None),
            DocumentPermission.expires_at > datetime.now(timezone.utc),
        ),
    ).exists()

def _grant_creator_permissions(db: Session, document: Document, subject: str) -> None:
    """Give the authenticated creator the four initial permissions on a new document."""
    for permission in ("read", "write", "approve", "download"):
        db.add(DocumentPermission(
            tenant_id=document.tenant_id,
            document_id=document.id,
            subject=subject,
            permission=permission,
            granted_by_subject=subject,
        ))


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
    ).where(Document.tenant_id == tenant_id, _visible_document_filter(principal))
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
    statement = select(Document).where(Document.tenant_id == tenant_id, _visible_document_filter(principal))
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
        _grant_creator_permissions(db, item, principal.subject)
        db.add(AuditEvent(
            tenant_id=tenant_id, actor_subject=principal.subject,
            action="document.created", target_type="document", target_id=str(item.id),
        ))
        db.add(AuditEvent(
            tenant_id=tenant_id,
            actor_subject=principal.subject,
            action="document.creator_permissions_granted",
            target_type="document",
            target_id=str(item.id),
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
    _require_document_permission(db, document_uuid, tenant_id, principal.subject, "write")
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
    _require_document_permission(db, document_uuid, tenant_id, principal.subject, "read")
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
    _require_document_permission(db, document_uuid, tenant_id, principal.subject, "write")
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


@router.get("/{document_uuid}/permissions", response_model=list[DocumentPermissionRead])
def list_document_permissions(
    document_uuid: uuid.UUID,
    principal: Principal = Depends(require_scope("documents:acl_manage")),
    db: Session = Depends(get_db),
) -> list[DocumentPermission]:
    tenant_id = uuid.UUID(principal.tenant_id)
    _document_for_tenant(db, document_uuid, tenant_id)
    statement = (
        select(DocumentPermission)
        .where(
            DocumentPermission.tenant_id == tenant_id,
            DocumentPermission.document_id == document_uuid,
            DocumentPermission.revoked_at.is_(None),
        )
        .order_by(DocumentPermission.created_at.desc())
    )
    return list(db.scalars(statement).all())


@router.post(
    "/{document_uuid}/permissions",
    response_model=DocumentPermissionRead,
    status_code=status.HTTP_201_CREATED,
)
def grant_document_permission(
    document_uuid: uuid.UUID,
    payload: DocumentPermissionCreate,
    principal: Principal = Depends(require_scope("documents:acl_manage")),
    db: Session = Depends(get_db),
) -> DocumentPermission:
    tenant_id = uuid.UUID(principal.tenant_id)
    _document_for_tenant(db, document_uuid, tenant_id)
    subject = payload.subject.strip()
    if not subject:
        raise HTTPException(status_code=422, detail="subject must not be blank")
    now = datetime.now(timezone.utc)
    active_grant = db.scalar(
        select(DocumentPermission).where(
            DocumentPermission.tenant_id == tenant_id,
            DocumentPermission.document_id == document_uuid,
            DocumentPermission.subject == subject,
            DocumentPermission.permission == payload.permission,
            DocumentPermission.revoked_at.is_(None),
            or_(DocumentPermission.expires_at.is_(None), DocumentPermission.expires_at > now),
        )
    )
    if active_grant is not None:
        raise HTTPException(status_code=409, detail="An active permission already exists")
    grant = DocumentPermission(
        tenant_id=tenant_id,
        document_id=document_uuid,
        subject=subject,
        permission=payload.permission,
        granted_by_subject=principal.subject,
        expires_at=payload.expires_at,
    )
    db.add(grant)
    db.flush()
    db.add(AuditEvent(
        tenant_id=tenant_id,
        actor_subject=principal.subject,
        action="document.permission_granted",
        target_type="document_permission",
        target_id=str(grant.id),
    ))
    db.commit()
    db.refresh(grant)
    return grant


@router.delete("/{document_uuid}/permissions/{permission_uuid}", status_code=status.HTTP_204_NO_CONTENT)
def revoke_document_permission(
    document_uuid: uuid.UUID,
    permission_uuid: uuid.UUID,
    principal: Principal = Depends(require_scope("documents:acl_manage")),
    db: Session = Depends(get_db),
) -> None:
    tenant_id = uuid.UUID(principal.tenant_id)
    _document_for_tenant(db, document_uuid, tenant_id)
    grant = db.scalar(select(DocumentPermission).where(
        DocumentPermission.id == permission_uuid,
        DocumentPermission.tenant_id == tenant_id,
        DocumentPermission.document_id == document_uuid,
    ))
    if grant is None:
        raise HTTPException(status_code=404, detail="Document permission not found")
    if grant.revoked_at is None:
        grant.revoked_at = datetime.now(timezone.utc)
        db.add(AuditEvent(
            tenant_id=tenant_id,
            actor_subject=principal.subject,
            action="document.permission_revoked",
            target_type="document_permission",
            target_id=str(grant.id),
        ))
        db.commit()
    return None


@router.get("/{document_uuid}/versions", response_model=list[DocumentVersionRead])
def list_document_versions(
    document_uuid: uuid.UUID,
    limit: int = Query(default=100, ge=1, le=200),
    principal: Principal = Depends(require_scope("documents:read")),
    db: Session = Depends(get_db),
) -> list[DocumentVersion]:
    """List immutable version metadata without exposing private storage keys or file bytes."""
    tenant_id = uuid.UUID(principal.tenant_id)
    _document_for_tenant(db, document_uuid, tenant_id)
    _require_document_permission(db, document_uuid, tenant_id, principal.subject, "read")
    statement = (
        select(DocumentVersion)
        .where(
            DocumentVersion.tenant_id == tenant_id,
            DocumentVersion.document_id == document_uuid,
        )
        .order_by(DocumentVersion.version_number.desc())
        .limit(limit)
    )
    return list(db.scalars(statement).all())


@router.get(
    "/{document_uuid}/versions/{version_uuid}",
    response_model=DocumentVersionRead,
)
def get_document_version(
    document_uuid: uuid.UUID,
    version_uuid: uuid.UUID,
    principal: Principal = Depends(require_scope("documents:read")),
    db: Session = Depends(get_db),
) -> DocumentVersion:
    """Return version metadata only; file content remains inaccessible through this route."""
    tenant_id = uuid.UUID(principal.tenant_id)
    _document_for_tenant(db, document_uuid, tenant_id)
    _require_document_permission(db, document_uuid, tenant_id, principal.subject, "read")
    version = db.scalar(
        select(DocumentVersion).where(
            DocumentVersion.id == version_uuid,
            DocumentVersion.tenant_id == tenant_id,
            DocumentVersion.document_id == document_uuid,
        )
    )
    if version is None:
        raise HTTPException(status_code=404, detail="Document version not found")
    return version



_PREVIEW_CONTENT_TYPES = {
    "application/pdf": ".pdf",
    "image/png": ".png",
    "image/jpeg": ".jpg",
}


def _private_document_storage(*, preview: bool = False) -> LocalPrivateStorage:
    from app.settings import settings

    if preview and not settings.document_preview_enabled:
        raise HTTPException(status_code=503, detail="Inline preview is not enabled")
    if not settings.document_storage_root:
        raise HTTPException(status_code=503, detail="Secure document storage is not configured")
    try:
        return LocalPrivateStorage(settings.document_storage_root)
    except (OSError, ValueError) as exc:
        raise HTTPException(status_code=503, detail="Secure document storage is unavailable") from exc


def _stream_document_version(
    document_uuid: uuid.UUID,
    version_uuid: uuid.UUID,
    principal: Principal,
    db: Session,
    *,
    download: bool,
) -> StreamingResponse:
    tenant_id = uuid.UUID(principal.tenant_id)
    _document_for_tenant(db, document_uuid, tenant_id)
    _require_document_permission(
        db, document_uuid, tenant_id, principal.subject,
        "download" if download else "read",
    )
    version = db.scalar(
        select(DocumentVersion).where(
            DocumentVersion.id == version_uuid,
            DocumentVersion.tenant_id == tenant_id,
            DocumentVersion.document_id == document_uuid,
        )
    )
    if version is None:
        raise HTTPException(status_code=404, detail="Document version not found")

    # Never render active content (HTML/SVG/XML/Office/macros/archives) inline.
    if not download and version.content_type not in _PREVIEW_CONTENT_TYPES:
        raise HTTPException(status_code=415, detail="This file type is not supported for inline preview")

    storage = _private_document_storage(preview=not download)
    try:
        if not storage.verify(version.storage_key, version.sha256, version.byte_size):
            db.add(AuditEvent(
                tenant_id=tenant_id,
                actor_subject=principal.subject,
                action="document.integrity_check_failed",
                target_type="document_version",
                target_id=str(version.id),
            ))
            db.commit()
            raise HTTPException(status_code=409, detail="Document integrity verification failed")
        source = storage.open(version.storage_key)
        if not download:
            signature = source.read(8)
            source.seek(0)
            expected_signatures = {
                "application/pdf": (b"%PDF-",),
                "image/png": (b"\\x89PNG\\r\\n\\x1a\\n",),
                "image/jpeg": (b"\\xff\\xd8\\xff",),
            }
            if not any(signature.startswith(item) for item in expected_signatures[version.content_type]):
                source.close()
                raise HTTPException(status_code=415, detail="File signature does not match its preview type")
    except HTTPException:
        raise
    except (OSError, ValueError) as exc:
        raise HTTPException(status_code=404, detail="Document content is unavailable") from exc

    safe_name = version.original_filename.replace("\\", "_").replace("/", "_").replace('"', "_")
    disposition = "attachment" if download else "inline"
    media_type = version.content_type if not download else "application/octet-stream"

    def chunks():
        try:
            with source:
                while True:
                    chunk = source.read(64 * 1024)
                    if not chunk:
                        break
                    yield chunk
        finally:
            source.close()

    db.add(AuditEvent(
        tenant_id=tenant_id,
        actor_subject=principal.subject,
        action="document.downloaded" if download else "document.previewed",
        target_type="document_version",
        target_id=str(version.id),
    ))
    db.commit()

    return StreamingResponse(
        chunks(),
        media_type=media_type,
        headers={
            "Content-Disposition": f"{disposition}; filename*=UTF-8''{quote(safe_name)}",
            "Content-Length": str(version.byte_size),
            "X-Content-Type-Options": "nosniff",
            "Content-Security-Policy": "default-src 'none'; sandbox",
            "Cache-Control": "private, no-store, max-age=0",
            "Pragma": "no-cache",
            "Referrer-Policy": "no-referrer",
        },
    )


@router.get("/{document_uuid}/versions/{version_uuid}/preview")
def preview_document_version(
    document_uuid: uuid.UUID,
    version_uuid: uuid.UUID,
    principal: Principal = Depends(require_scope("documents:read")),
    db: Session = Depends(get_db),
):
    """Stream an allowlisted PDF/image inline after tenant ACL and SHA-256 checks."""
    return _stream_document_version(
        document_uuid, version_uuid, principal, db, download=False
    )


@router.get("/{document_uuid}/versions/{version_uuid}/download")
def download_document_version(
    document_uuid: uuid.UUID,
    version_uuid: uuid.UUID,
    principal: Principal = Depends(require_scope("documents:read")),
    db: Session = Depends(get_db),
):
    """Download the original only with an explicit, separate download grant."""
    return _stream_document_version(
        document_uuid, version_uuid, principal, db, download=True
    )
