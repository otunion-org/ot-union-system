import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import AuditEvent, Document, DocumentPermission, DocumentVersion, SignatureEvidence, SignatureParticipant, SignatureRequest, UserAccount
from app.schemas import SignatureParticipantRead, SignatureRequestCreate, SignatureRequestDetail, SignatureRequestRead, SignatureVerificationRead
from app.security import Principal, require_scope

router = APIRouter(prefix="/signature-requests", tags=["electronic signatures"])


def _request(db: Session, request_id: uuid.UUID, tenant_id: uuid.UUID) -> SignatureRequest:
    item = db.scalar(select(SignatureRequest).where(
        SignatureRequest.id == request_id, SignatureRequest.tenant_id == tenant_id
    ))
    if item is None:
        raise HTTPException(status_code=404, detail="Signature request not found")
    return item


def _ensure_request_not_expired(
    item: SignatureRequest, actor_subject: str, db: Session
) -> None:
    """Persist expiry before rejecting any action on an expired request."""
    if item.status not in {"pending", "partially_signed"} or item.expires_at is None:
        return
    expiry = item.expires_at
    if expiry.tzinfo is None:
        expiry = expiry.replace(tzinfo=timezone.utc)
    if expiry <= datetime.now(timezone.utc):
        item.status = "expired"
        db.add(AuditEvent(
            tenant_id=item.tenant_id, actor_subject=actor_subject,
            action="signature.request_expired", target_type="signature_request",
            target_id=str(item.id),
        ))
        db.commit()
        raise HTTPException(status_code=410, detail="Signature request has expired")


@router.post("", response_model=SignatureRequestRead, status_code=status.HTTP_201_CREATED)
def create_signature_request(
    payload: SignatureRequestCreate,
    principal: Principal = Depends(require_scope("documents:sign_request")),
    db: Session = Depends(get_db),
):
    tenant_id = uuid.UUID(principal.tenant_id)
    version = db.scalar(select(DocumentVersion).where(
        DocumentVersion.id == payload.document_version_id,
        DocumentVersion.tenant_id == tenant_id,
    ))
    if version is None:
        raise HTTPException(status_code=404, detail="Document version not found")
    document = db.scalar(select(Document).where(
        Document.id == version.document_id, Document.tenant_id == tenant_id
    ))
    if document is None:
        raise HTTPException(status_code=404, detail="Document not found")
    # Match the document ACL policy: creator status alone does not bypass
    # an explicit grant revocation or expiry.
    can_write = db.scalar(select(DocumentPermission.id).where(
        DocumentPermission.tenant_id == tenant_id,
        DocumentPermission.document_id == document.id,
        DocumentPermission.subject == principal.subject,
        DocumentPermission.permission == "write",
        DocumentPermission.revoked_at.is_(None),
        (DocumentPermission.expires_at.is_(None) | (DocumentPermission.expires_at > datetime.now(timezone.utc))),
    ).limit(1)) is not None
    if not can_write:
        raise HTTPException(status_code=403, detail="Document write permission required")
    # Only active, provisioned identities in this tenant may be assigned as signers.
    active_subjects = set(db.scalars(select(UserAccount.subject).where(
        UserAccount.tenant_id == tenant_id,
        UserAccount.subject.in_(payload.participant_subjects),
        UserAccount.is_active.is_(True),
    )).all())
    missing_subjects = set(payload.participant_subjects) - active_subjects
    if missing_subjects:
        raise HTTPException(
            status_code=422,
            detail="Every signer must have an active account in this organization",
        )
    item = SignatureRequest(
        tenant_id=tenant_id, document_id=document.id,
        document_version_id=version.id, document_sha256=version.sha256,
        workflow_mode=payload.workflow_mode, expires_at=payload.expires_at,
        created_by_subject=principal.subject, status="pending",
    )
    db.add(item)
    try:
        db.flush()
        for index, subject in enumerate(payload.participant_subjects, start=1):
            db.add(SignatureParticipant(
                tenant_id=tenant_id, request_id=item.id, subject=subject,
                sequence_number=index, status="pending",
            ))
        db.add(AuditEvent(
            tenant_id=tenant_id, actor_subject=principal.subject,
            action="signature.request_created", target_type="signature_request",
            target_id=str(item.id),
        ))
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="Could not create signature request") from exc
    db.refresh(item)
    return item


@router.get("", response_model=list[SignatureRequestRead])
def list_signature_requests(
    principal: Principal = Depends(require_scope("documents:read")),
    db: Session = Depends(get_db),
):
    tenant_id = uuid.UUID(principal.tenant_id)
    return list(db.scalars(select(SignatureRequest).where(
        SignatureRequest.tenant_id == tenant_id,
        (SignatureRequest.created_by_subject == principal.subject) | select(SignatureParticipant.id).where(
            SignatureParticipant.tenant_id == tenant_id,
            SignatureParticipant.request_id == SignatureRequest.id,
            SignatureParticipant.subject == principal.subject,
        ).exists(),
    ).order_by(SignatureRequest.created_at.desc())).all())


@router.get("/{request_id}", response_model=SignatureRequestDetail)
def get_signature_request(
    request_id: uuid.UUID,
    principal: Principal = Depends(require_scope("documents:read")),
    db: Session = Depends(get_db),
):
    tenant_id = uuid.UUID(principal.tenant_id)
    item = _request(db, request_id, tenant_id)
    is_participant = db.scalar(select(SignatureParticipant.id).where(
        SignatureParticipant.tenant_id == tenant_id,
        SignatureParticipant.request_id == item.id,
        SignatureParticipant.subject == principal.subject,
    ).limit(1)) is not None
    if item.created_by_subject != principal.subject and not is_participant:
        raise HTTPException(status_code=403, detail="Signature request access denied")
    participants = list(db.scalars(select(SignatureParticipant).where(
        SignatureParticipant.tenant_id == tenant_id,
        SignatureParticipant.request_id == item.id,
    ).order_by(SignatureParticipant.sequence_number)).all())
    return SignatureRequestDetail(
        **{field: getattr(item, field) for field in (
            "id", "document_id", "document_version_id", "document_sha256",
            "workflow_mode", "status", "created_by_subject", "created_at", "expires_at", "cancelled_at",
        )},
        participants=[SignatureParticipantRead.model_validate(p) for p in participants],
    )


@router.post("/{request_id}/cancel", response_model=SignatureRequestRead)
def cancel_signature_request(
    request_id: uuid.UUID,
    principal: Principal = Depends(require_scope("documents:sign_request")),
    db: Session = Depends(get_db),
):
    item = _request(db, request_id, uuid.UUID(principal.tenant_id))
    if item.created_by_subject != principal.subject:
        raise HTTPException(status_code=403, detail="Only the requester can cancel this request")
    _ensure_request_not_expired(item, principal.subject, db)
    if item.status not in {"pending", "partially_signed"}:
        raise HTTPException(status_code=409, detail="Signature request is no longer cancellable")
    item.status = "cancelled"
    item.cancelled_at = datetime.now(timezone.utc)
    db.add(AuditEvent(
        tenant_id=item.tenant_id, actor_subject=principal.subject,
        action="signature.request_cancelled", target_type="signature_request",
        target_id=str(item.id),
    ))
    db.commit()
    db.refresh(item)
    return item


@router.post("/{request_id}/participants/{participant_id}/decline", response_model=SignatureRequestRead)
def decline_signature(
    request_id: uuid.UUID,
    participant_id: uuid.UUID,
    principal: Principal = Depends(require_scope("documents:sign_own")),
    db: Session = Depends(get_db),
):
    tenant_id = uuid.UUID(principal.tenant_id)
    item = _request(db, request_id, tenant_id)
    participant = db.scalar(select(SignatureParticipant).where(
        SignatureParticipant.id == participant_id,
        SignatureParticipant.request_id == item.id,
        SignatureParticipant.tenant_id == tenant_id,
        SignatureParticipant.subject == principal.subject,
    ))
    if participant is None:
        raise HTTPException(status_code=404, detail="Signer participant not found")
    _ensure_request_not_expired(item, principal.subject, db)
    if item.status not in {"pending", "partially_signed"} or participant.status != "pending":
        raise HTTPException(status_code=409, detail="Signature request is not awaiting this signer")
    participant.status = "declined"
    participant.declined_at = datetime.now(timezone.utc)
    item.status = "declined"
    db.add(AuditEvent(
        tenant_id=tenant_id, actor_subject=principal.subject,
        action="signature.declined", target_type="signature_request",
        target_id=str(item.id),
    ))
    db.commit()
    db.refresh(item)
    return item


@router.post("/{request_id}/participants/{participant_id}/sign-session", status_code=status.HTTP_503_SERVICE_UNAVAILABLE)
def start_sign_session(
    request_id: uuid.UUID,
    participant_id: uuid.UUID,
    principal: Principal = Depends(require_scope("documents:sign_own")),
    db: Session = Depends(get_db),
):
    tenant_id = uuid.UUID(principal.tenant_id)
    item = _request(db, request_id, tenant_id)
    participant = db.scalar(select(SignatureParticipant).where(
        SignatureParticipant.id == participant_id,
        SignatureParticipant.request_id == item.id,
        SignatureParticipant.tenant_id == tenant_id,
        SignatureParticipant.subject == principal.subject,
        SignatureParticipant.status == "pending",
    ))
    if participant is None or item.status not in {"pending", "partially_signed"}:
        raise HTTPException(status_code=404, detail="Pending signer participant not found")
    _ensure_request_not_expired(item, principal.subject, db)
    earlier_pending = None
    if item.workflow_mode == "sequential":
        earlier_pending = db.scalar(select(SignatureParticipant.id).where(
            SignatureParticipant.tenant_id == tenant_id,
            SignatureParticipant.request_id == item.id,
            SignatureParticipant.sequence_number < participant.sequence_number,
            SignatureParticipant.status == "pending",
        ).limit(1))
    if earlier_pending is not None:
        raise HTTPException(
            status_code=409,
            detail="An earlier signer must complete their step first",
        )
    # No provider has been selected or configured. Never simulate a signature.
    raise HTTPException(status_code=503, detail="Qualified signature provider is not configured; no signature was created")


@router.get("/{request_id}/verification", response_model=SignatureVerificationRead)
def verify_signature_request(
    request_id: uuid.UUID,
    principal: Principal = Depends(require_scope("documents:signature_verify")),
    db: Session = Depends(get_db),
):
    item = _request(db, request_id, uuid.UUID(principal.tenant_id))
    count = db.scalar(select(func.count(SignatureEvidence.id)).where(
        SignatureEvidence.tenant_id == item.tenant_id,
        SignatureEvidence.request_id == item.id,
    )) or 0
    return SignatureVerificationRead(
        request_id=item.id, status=item.status, document_sha256=item.document_sha256,
        provider_configured=False, evidence_count=count,
        message="Provider integration is not configured. No legal signature can currently be verified.",
    )
