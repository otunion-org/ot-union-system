import pytest
from fastapi import HTTPException
from sqlalchemy import create_engine, select, func
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.database import Base
from app.models import Tenant, ClauseReview, AuditEvent
from app.routers.collective_agreements import (
    create_agreement, create_chapter, create_clause, create_review,
    list_clauses, list_reviews, approve_clause_source, import_agreement_draft,
)
from app.schemas import AgreementVersionCreate, AgreementChapterCreate, AgreementClauseCreate, ClauseReviewCreate, AgreementClauseApprove, AgreementDraftImport
from app.security import Principal, require_scope


@pytest.fixture()
def db():
    engine = create_engine("sqlite+pysqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    with Session(engine, expire_on_commit=False) as session:
        yield session
    Base.metadata.drop_all(engine)
    engine.dispose()


@pytest.fixture()
def tenants(db):
    first = Tenant(name="OT Union", slug="agreement-test-a")
    second = Tenant(name="Other", slug="agreement-test-b")
    db.add_all([first, second])
    db.commit()
    return first, second


def principal(tenant, scopes=frozenset({"agreement:read", "agreement:write", "agreement:review"})):
    return Principal(subject="reviewer", tenant_id=str(tenant.id), scopes=scopes)


def setup_clause(db, tenant):
    p = principal(tenant)
    version = create_agreement(AgreementVersionCreate(
        title="Хамтын гэрээ 2025–2027", term_start="2025-01-01", term_end="2027-12-31",
    ), p, db)
    chapter = create_chapter(version.id, AgreementChapterCreate(
        chapter_number=1, title_mn="Нийтлэг үндэслэл",
    ), p, db)
    clause = create_clause(version.id, AgreementClauseCreate(
        chapter_id=chapter.id, clause_number="1.1", text_mn="Туршилтын эх бичвэр",
    ), p, db)
    return version, chapter, clause


def test_collective_agreement_records_are_tenant_scoped(db, tenants):
    first, second = tenants
    version, _, clause = setup_clause(db, first)
    with pytest.raises(HTTPException) as error:
        list_clauses(version.id, principal(second), db)
    assert error.value.status_code == 404
    with pytest.raises(HTTPException) as error:
        create_review(clause.id, ClauseReviewCreate(
            implementation_status="implemented", union_assessment="Хэрэгжсэн",
        ), principal(second), db)
    assert error.value.status_code == 404


def test_clause_reviews_are_append_only_and_audited(db, tenants):
    tenant, _ = tenants
    _, _, clause = setup_clause(db, tenant)
    p = principal(tenant)
    first = create_review(clause.id, ClauseReviewCreate(
        implementation_status="in_progress", union_assessment="Хэрэгжилт үргэлжилж байна",
    ), p, db)
    second = create_review(clause.id, ClauseReviewCreate(
        implementation_status="implemented", union_assessment="Нотолгоотойгоор хэрэгжсэн",
    ), p, db)
    assert first.id != second.id
    assert len(list_reviews(clause.id, p, db)) == 2
    assert db.scalar(select(func.count()).select_from(ClauseReview)) == 2
    actions = list(db.scalars(select(AuditEvent.action)).all())
    assert actions.count("agreement.clause_review_created") == 2


def test_review_requires_review_scope(db, tenants):
    tenant, _ = tenants
    reader = principal(tenant, frozenset({"agreement:read"}))
    with pytest.raises(HTTPException) as error:
        require_scope("agreement:review")(principal=reader)
    assert error.value.status_code == 403


def test_clause_source_approval_requires_matching_registered_pdf_checksum(db, tenants):
    tenant, _ = tenants
    version, _, clause = setup_clause(db, tenant)
    version.source_sha256 = "c922ac2da5268ae874d35fd4d14b5eac15b84b66e27e613d3aad56916bd3c5aa"
    db.commit()
    p = principal(tenant)
    with pytest.raises(HTTPException) as error:
        approve_clause_source(clause.id, AgreementClauseApprove(
            source_sha256="0" * 64,
            confirmation="I_VISUALLY_VERIFIED_AGAINST_SIGNED_MONGOLIAN_SOURCE",
        ), p, db)
    assert error.value.status_code == 409
    approved = approve_clause_source(clause.id, AgreementClauseApprove(
        source_sha256=version.source_sha256,
        confirmation="I_VISUALLY_VERIFIED_AGAINST_SIGNED_MONGOLIAN_SOURCE",
    ), p, db)
    assert approved.source_review_status == "approved"
    assert approved.approved_by == p.subject
    assert db.scalar(select(func.count()).select_from(AuditEvent).where(
        AuditEvent.action == "agreement.clause_source_approved"
    )) == 1


def test_clause_source_approval_is_not_granted_to_legal_officer(db, tenants):
    tenant, _ = tenants
    _, _, clause = setup_clause(db, tenant)
    legal = principal(tenant, frozenset({"agreement:read", "agreement:review"}))
    with pytest.raises(HTTPException) as error:
        require_scope("agreement:approve")(principal=legal)
    assert error.value.status_code == 403


def draft_payload(counts=None):
    counts = counts or {1: 2, 2: 7, 3: 7, 4: 16, 5: 12, 6: 7, 7: 8, 8: 6, 9: 13, 10: 7}
    clauses = []
    for chapter, total in counts.items():
        for index in range(1, total + 1):
            clauses.append({
                "number": f"{chapter}.{index}",
                "chapter": chapter,
                "text_mn": f"Туршилтын ноорог заалт {chapter}.{index}",
                "source_page_start": 3 + chapter,
                "source_page_end": 3 + chapter,
            })
    return AgreementDraftImport(
        title="Оюу толгой компанийн 2025–2027 оны хамтын гэрээ",
        term_start="2025-01-01",
        term_end="2027-12-31",
        signed_at="2024-11-21",
        source_sha256="c922ac2da5268ae874d35fd4d14b5eac15b84b66e27e613d3aad56916bd3c5aa",
        clauses=clauses,
    )


def test_bulk_draft_import_creates_10_chapters_and_85_unapproved_clauses(db, tenants):
    from app.models import AgreementVersion, AgreementChapter, AgreementClause

    tenant, _ = tenants
    result = import_agreement_draft(draft_payload(), principal(tenant), db)
    assert result["chapter_count"] == 10
    assert result["clause_count"] == 85
    assert result["source_review_status"] == "needs_visual_verification"
    assert result["implementation_status"] == "not_assessed"
    assert db.scalar(select(func.count()).select_from(AgreementVersion)) == 1
    assert db.scalar(select(func.count()).select_from(AgreementChapter)) == 10
    assert db.scalar(select(func.count()).select_from(AgreementClause)) == 85
    assert db.scalar(select(func.count()).select_from(AgreementClause).where(
        AgreementClause.source_review_status == "needs_visual_verification"
    )) == 85
    assert db.scalar(select(func.count()).select_from(AuditEvent).where(
        AuditEvent.action == "agreement.draft_imported"
    )) == 1


def test_bulk_draft_import_is_idempotent(db, tenants):
    tenant, _ = tenants
    first = import_agreement_draft(draft_payload(), principal(tenant), db)
    second = import_agreement_draft(draft_payload(), principal(tenant), db)
    assert first["agreement_id"] == second["agreement_id"]
    assert second["already_imported"] is True
    assert db.scalar(select(func.count()).select_from(AuditEvent).where(
        AuditEvent.action == "agreement.draft_imported"
    )) == 1


def test_bulk_draft_import_rejects_84_clause_payload(db, tenants):
    tenant, _ = tenants
    payload = draft_payload()
    payload.clauses.pop()
    with pytest.raises(HTTPException) as error:
        import_agreement_draft(payload, principal(tenant), db)
    assert error.value.status_code == 422
