import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import AuditEvent, DocumentRecord, DocumentVersion, utc_now
from app.schemas import DocumentCreate, DocumentRead, DocumentVersionCreate, DocumentVersionRead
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


@router.get("", response_model=list[DocumentRead])
def list_documents(
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    q: str | None = Query(default=None, min_length=1, max_length=120),
    direction: str | None = Query(default=None, pattern=r"^(incoming|outgoing|internal)$"),
    principal: Principal = Depends(require_scope("documents:read")),
    db: Session = Depends(get_db),
) -> list[DocumentRecord]:
    tenant_id = uuid.UUID(principal.tenant_id)
    statement = select(DocumentRecord).where(DocumentRecord.tenant_id == tenant_id)
    if q:
        term = f"%{q.strip()}%"
        statement = statement.where(
            DocumentRecord.title.ilike(term) | DocumentRecord.document_number.ilike(term)
        )
    if direction:
        statement = statement.where(DocumentRecord.direction == direction)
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
    document = DocumentRecord(
        tenant_id=tenant_id,
        document_number=payload.document_number,
        title=payload.title,
        direction=payload.direction,
        document_type=payload.document_type,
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
        change_note=payload.change_note, file_object_key=payload.file_object_key,
        checksum_sha256=payload.checksum_sha256, created_by=principal.subject,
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
