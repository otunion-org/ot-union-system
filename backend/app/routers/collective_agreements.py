import uuid
from collections import Counter
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import (
    AgreementVersion, AgreementChapter, AgreementClause, ClauseObligation,
    ClauseReview, ClauseEvidenceLink, DocumentRecord, AuditEvent,
)
from app.schemas import (
    AgreementVersionCreate, AgreementVersionRead, AgreementChapterCreate,
    AgreementChapterRead, AgreementClauseCreate, AgreementClauseRead,
    ClauseObligationCreate, ClauseObligationRead, ClauseReviewCreate,
    ClauseReviewRead, ClauseEvidenceCreate, ClauseEvidenceRead, AgreementClauseApprove,
    AgreementDraftImport,
)
from app.security import Principal, require_scope

router = APIRouter(prefix="/collective-agreements", tags=["collective-agreements"])


def _version(db: Session, version_id: uuid.UUID, tenant_id: uuid.UUID) -> AgreementVersion:
    row = db.scalar(select(AgreementVersion).where(
        AgreementVersion.id == version_id, AgreementVersion.tenant_id == tenant_id
    ))
    if row is None:
        raise HTTPException(status_code=404, detail="Agreement not found")
    return row


def _clause(db: Session, clause_id: uuid.UUID, tenant_id: uuid.UUID) -> AgreementClause:
    row = db.scalar(select(AgreementClause).where(
        AgreementClause.id == clause_id, AgreementClause.tenant_id == tenant_id
    ))
    if row is None:
        raise HTTPException(status_code=404, detail="Agreement clause not found")
    return row




@router.post("/import-draft", status_code=status.HTTP_200_OK)
def import_agreement_draft(
    payload: AgreementDraftImport,
    principal: Principal = Depends(require_scope("agreement:write")),
    db: Session = Depends(get_db),
):
    """Idempotently stage the 2025–2027 source-bound draft; never approves clause text."""
    tenant_id = uuid.UUID(principal.tenant_id)
    if payload.term_end < payload.term_start:
        raise HTTPException(status_code=422, detail="Agreement term end must not precede start")

    numbers = [item.number for item in payload.clauses]
    counts = Counter(item.chapter for item in payload.clauses)
    expected_counts = {1: 2, 2: 7, 3: 7, 4: 16, 5: 12, 6: 7, 7: 8, 8: 6, 9: 13, 10: 7}
    if len(numbers) != 85 or len(set(numbers)) != 85:
        raise HTTPException(status_code=422, detail="Draft must contain exactly 85 unique clause numbers")
    if dict(counts) != expected_counts:
        raise HTTPException(status_code=422, detail="Chapter clause distribution does not match the source audit")
    for item in payload.clauses:
        if int(item.number.split(".", 1)[0]) != item.chapter:
            raise HTTPException(status_code=422, detail=f"Clause {item.number} does not belong to chapter {item.chapter}")
        if item.source_page_end < item.source_page_start:
            raise HTTPException(status_code=422, detail=f"Invalid source page range for clause {item.number}")

    existing = db.scalar(select(AgreementVersion).where(
        AgreementVersion.tenant_id == tenant_id,
        AgreementVersion.title == payload.title,
        AgreementVersion.term_start == payload.term_start,
    ))
    if existing is not None:
        if (existing.source_sha256 or "").lower() != payload.source_sha256.lower():
            raise HTTPException(status_code=409, detail="An agreement with this title and term exists with a different source checksum")
        existing_chapters = list(db.scalars(select(AgreementChapter).where(
            AgreementChapter.tenant_id == tenant_id,
            AgreementChapter.agreement_version_id == existing.id,
        )).all())
        existing_clauses = list(db.scalars(select(AgreementClause).where(
            AgreementClause.tenant_id == tenant_id,
            AgreementClause.agreement_version_id == existing.id,
        )).all())
        if len(existing_chapters) != 10 or len(existing_clauses) != 85:
            raise HTTPException(status_code=409, detail="A partial draft already exists; manual reconciliation is required")
        return {
            "agreement_id": str(existing.id), "chapter_count": 10, "clause_count": 85,
            "source_review_status": existing.source_review_status, "already_imported": True,
            "implementation_status": "not_assessed",
        }

    version = AgreementVersion(
        tenant_id=tenant_id, title=payload.title, term_start=payload.term_start,
        term_end=payload.term_end, signed_at=payload.signed_at,
        source_sha256=payload.source_sha256.lower(),
        source_review_status="needs_visual_verification", created_by=principal.subject,
    )
    db.add(version)
    db.flush()
    chapter_rows = {}
    roman = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X"]
    for number, numeral in enumerate(roman, start=1):
        chapter = AgreementChapter(
            tenant_id=tenant_id, agreement_version_id=version.id,
            chapter_number=number, title_mn=f"{numeral} БҮЛЭГ",
        )
        db.add(chapter)
        chapter_rows[number] = chapter
    db.flush()
    for item in payload.clauses:
        db.add(AgreementClause(
            tenant_id=tenant_id, agreement_version_id=version.id,
            chapter_id=chapter_rows[item.chapter].id, clause_number=item.number,
            text_mn=item.text_mn, source_page_start=item.source_page_start,
            source_page_end=item.source_page_end,
            source_review_status="needs_visual_verification",
        ))
    db.add(AuditEvent(
        tenant_id=tenant_id, actor_subject=principal.subject,
        action="agreement.draft_imported", target_type="agreement_version",
        target_id=str(version.id),
    ))
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="Agreement draft conflicts with an existing record") from exc
    db.refresh(version)
    return {
        "agreement_id": str(version.id), "chapter_count": 10, "clause_count": 85,
        "source_review_status": version.source_review_status, "already_imported": False,
        "implementation_status": "not_assessed",
    }

@router.get("", response_model=list[AgreementVersionRead])
def list_agreements(
    principal: Principal = Depends(require_scope("agreement:read")),
    db: Session = Depends(get_db),
):
    tenant_id = uuid.UUID(principal.tenant_id)
    return list(db.scalars(
        select(AgreementVersion).where(AgreementVersion.tenant_id == tenant_id)
        .order_by(AgreementVersion.term_start.desc()).limit(100)
    ).all())


@router.post("", response_model=AgreementVersionRead, status_code=status.HTTP_201_CREATED)
def create_agreement(
    payload: AgreementVersionCreate,
    principal: Principal = Depends(require_scope("agreement:write")),
    db: Session = Depends(get_db),
):
    tenant_id = uuid.UUID(principal.tenant_id)
    if payload.term_end < payload.term_start:
        raise HTTPException(status_code=422, detail="Agreement term end must not precede start")
    if payload.source_document_id:
        source = db.scalar(select(DocumentRecord).where(
            DocumentRecord.id == payload.source_document_id,
            DocumentRecord.tenant_id == tenant_id,
        ))
        if source is None:
            raise HTTPException(status_code=404, detail="Source document not found")
    row = AgreementVersion(
        tenant_id=tenant_id, title=payload.title, term_start=payload.term_start,
        term_end=payload.term_end, signed_at=payload.signed_at,
        source_document_id=payload.source_document_id, source_sha256=payload.source_sha256,
        created_by=principal.subject,
    )
    db.add(row)
    db.flush()
    db.add(AuditEvent(
        tenant_id=tenant_id, actor_subject=principal.subject, action="agreement.created",
        target_type="agreement_version", target_id=str(row.id),
    ))
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="Agreement version already exists") from exc
    db.refresh(row)
    return row


@router.get("/{version_id}/chapters", response_model=list[AgreementChapterRead])
def list_chapters(
    version_id: uuid.UUID,
    principal: Principal = Depends(require_scope("agreement:read")),
    db: Session = Depends(get_db),
):
    tenant_id = uuid.UUID(principal.tenant_id)
    _version(db, version_id, tenant_id)
    return list(db.scalars(
        select(AgreementChapter).where(
            AgreementChapter.tenant_id == tenant_id,
            AgreementChapter.agreement_version_id == version_id,
        ).order_by(AgreementChapter.chapter_number).limit(50)
    ).all())


@router.post("/{version_id}/chapters", response_model=AgreementChapterRead, status_code=status.HTTP_201_CREATED)
def create_chapter(
    version_id: uuid.UUID, payload: AgreementChapterCreate,
    principal: Principal = Depends(require_scope("agreement:write")),
    db: Session = Depends(get_db),
):
    tenant_id = uuid.UUID(principal.tenant_id)
    _version(db, version_id, tenant_id)
    row = AgreementChapter(
        tenant_id=tenant_id, agreement_version_id=version_id,
        chapter_number=payload.chapter_number, title_mn=payload.title_mn,
    )
    db.add(row)
    db.add(AuditEvent(
        tenant_id=tenant_id, actor_subject=principal.subject, action="agreement.chapter_created",
        target_type="agreement_version", target_id=str(version_id),
    ))
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="Chapter number already exists") from exc
    db.refresh(row)
    return row


@router.get("/{version_id}/clauses", response_model=list[AgreementClauseRead])
def list_clauses(
    version_id: uuid.UUID,
    principal: Principal = Depends(require_scope("agreement:read")),
    db: Session = Depends(get_db),
):
    tenant_id = uuid.UUID(principal.tenant_id)
    _version(db, version_id, tenant_id)
    return list(db.scalars(
        select(AgreementClause).where(
            AgreementClause.tenant_id == tenant_id,
            AgreementClause.agreement_version_id == version_id,
        ).order_by(AgreementClause.clause_number).limit(300)
    ).all())


@router.post("/{version_id}/clauses", response_model=AgreementClauseRead, status_code=status.HTTP_201_CREATED)
def create_clause(
    version_id: uuid.UUID, payload: AgreementClauseCreate,
    principal: Principal = Depends(require_scope("agreement:write")),
    db: Session = Depends(get_db),
):
    tenant_id = uuid.UUID(principal.tenant_id)
    _version(db, version_id, tenant_id)
    chapter = db.scalar(select(AgreementChapter).where(
        AgreementChapter.id == payload.chapter_id,
        AgreementChapter.tenant_id == tenant_id,
        AgreementChapter.agreement_version_id == version_id,
    ))
    if chapter is None:
        raise HTTPException(status_code=404, detail="Agreement chapter not found")
    if payload.source_page_end and payload.source_page_start and payload.source_page_end < payload.source_page_start:
        raise HTTPException(status_code=422, detail="Source page end must not precede start")
    row = AgreementClause(
        tenant_id=tenant_id, agreement_version_id=version_id, chapter_id=chapter.id,
        clause_number=payload.clause_number, text_mn=payload.text_mn,
        source_page_start=payload.source_page_start, source_page_end=payload.source_page_end,
        source_review_status="needs_visual_verification",
    )
    db.add(row)
    db.flush()
    db.add(AuditEvent(
        tenant_id=tenant_id, actor_subject=principal.subject, action="agreement.clause_created",
        target_type="agreement_clause", target_id=str(row.id),
    ))
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="Clause number already exists") from exc
    db.refresh(row)
    return row


@router.post("/clauses/{clause_id}/obligations", response_model=ClauseObligationRead, status_code=status.HTTP_201_CREATED)
def create_obligation(
    clause_id: uuid.UUID, payload: ClauseObligationCreate,
    principal: Principal = Depends(require_scope("agreement:write")),
    db: Session = Depends(get_db),
):
    tenant_id = uuid.UUID(principal.tenant_id)
    _clause(db, clause_id, tenant_id)
    if payload.deadline_type == "fixed_date" and payload.due_date is None:
        raise HTTPException(status_code=422, detail="A fixed deadline requires due_date")
    row = ClauseObligation(
        tenant_id=tenant_id, clause_id=clause_id, responsible_party=payload.responsible_party,
        responsible_unit=payload.responsible_unit, obligation_summary=payload.obligation_summary,
        deadline_type=payload.deadline_type, due_date=payload.due_date, created_by=principal.subject,
    )
    db.add(row)
    db.add(AuditEvent(
        tenant_id=tenant_id, actor_subject=principal.subject, action="agreement.obligation_created",
        target_type="agreement_clause", target_id=str(clause_id),
    ))
    db.commit()
    db.refresh(row)
    return row


@router.get("/clauses/{clause_id}/obligations", response_model=list[ClauseObligationRead])
def list_obligations(
    clause_id: uuid.UUID,
    principal: Principal = Depends(require_scope("agreement:read")),
    db: Session = Depends(get_db),
):
    tenant_id = uuid.UUID(principal.tenant_id)
    _clause(db, clause_id, tenant_id)
    return list(db.scalars(
        select(ClauseObligation).where(
            ClauseObligation.tenant_id == tenant_id,
            ClauseObligation.clause_id == clause_id,
        ).order_by(ClauseObligation.created_at.desc()).limit(200)
    ).all())


@router.get("/clauses/{clause_id}/reviews", response_model=list[ClauseReviewRead])
def list_reviews(
    clause_id: uuid.UUID,
    principal: Principal = Depends(require_scope("agreement:read")),
    db: Session = Depends(get_db),
):
    tenant_id = uuid.UUID(principal.tenant_id)
    _clause(db, clause_id, tenant_id)
    return list(db.scalars(
        select(ClauseReview).where(
            ClauseReview.tenant_id == tenant_id, ClauseReview.clause_id == clause_id,
        ).order_by(ClauseReview.reviewed_at.desc()).limit(100)
    ).all())


@router.post("/clauses/{clause_id}/reviews", response_model=ClauseReviewRead, status_code=status.HTTP_201_CREATED)
def create_review(
    clause_id: uuid.UUID, payload: ClauseReviewCreate,
    principal: Principal = Depends(require_scope("agreement:review")),
    db: Session = Depends(get_db),
):
    tenant_id = uuid.UUID(principal.tenant_id)
    _clause(db, clause_id, tenant_id)
    if payload.review_period_start and payload.review_period_end and payload.review_period_end < payload.review_period_start:
        raise HTTPException(status_code=422, detail="Review period end must not precede start")
    row = ClauseReview(
        tenant_id=tenant_id, clause_id=clause_id, implementation_status=payload.implementation_status,
        review_period_start=payload.review_period_start, review_period_end=payload.review_period_end,
        union_assessment=payload.union_assessment, employer_response=payload.employer_response,
        reviewed_by=principal.subject,
    )
    db.add(row)
    db.add(AuditEvent(
        tenant_id=tenant_id, actor_subject=principal.subject, action="agreement.clause_review_created",
        target_type="agreement_clause", target_id=str(clause_id),
    ))
    db.commit()
    db.refresh(row)
    return row


@router.post("/reviews/{review_id}/evidence", response_model=ClauseEvidenceRead, status_code=status.HTTP_201_CREATED)
def link_evidence(
    review_id: uuid.UUID, payload: ClauseEvidenceCreate,
    principal: Principal = Depends(require_scope("agreement:evidence:write")),
    db: Session = Depends(get_db),
):
    tenant_id = uuid.UUID(principal.tenant_id)
    review = db.scalar(select(ClauseReview).where(
        ClauseReview.id == review_id, ClauseReview.tenant_id == tenant_id,
    ))
    if review is None:
        raise HTTPException(status_code=404, detail="Clause review not found")
    document = db.scalar(select(DocumentRecord).where(
        DocumentRecord.id == payload.document_id, DocumentRecord.tenant_id == tenant_id,
    ))
    if document is None:
        raise HTTPException(status_code=404, detail="Evidence document not found")
    row = ClauseEvidenceLink(
        tenant_id=tenant_id, clause_review_id=review_id, document_id=document.id,
        evidence_type=payload.evidence_type, description=payload.description, added_by=principal.subject,
    )
    db.add(row)
    db.add(AuditEvent(
        tenant_id=tenant_id, actor_subject=principal.subject, action="agreement.evidence_linked",
        target_type="clause_review", target_id=str(review_id),
    ))
    db.commit()
    db.refresh(row)
    return row


@router.post("/clauses/{clause_id}/approve-source", response_model=AgreementClauseRead)
def approve_clause_source(
    clause_id: uuid.UUID,
    payload: AgreementClauseApprove,
    principal: Principal = Depends(require_scope("agreement:approve")),
    db: Session = Depends(get_db),
):
    """Approve transcription only after checksum and signed-source visual verification."""
    from datetime import datetime, timezone
    tenant_id = uuid.UUID(principal.tenant_id)
    clause = _clause(db, clause_id, tenant_id)
    version = _version(db, clause.agreement_version_id, tenant_id)
    if not version.source_sha256 or payload.source_sha256.lower() != version.source_sha256.lower():
        raise HTTPException(status_code=409, detail="Source PDF checksum does not match the registered agreement")
    if clause.source_review_status == "approved":
        raise HTTPException(status_code=409, detail="Clause source has already been approved")
    clause.source_review_status = "approved"
    clause.approved_at = datetime.now(timezone.utc)
    clause.approved_by = principal.subject
    db.add(AuditEvent(
        tenant_id=tenant_id, actor_subject=principal.subject,
        action="agreement.clause_source_approved",
        target_type="agreement_clause", target_id=str(clause.id),
    ))
    db.commit()
    db.refresh(clause)
    return clause
