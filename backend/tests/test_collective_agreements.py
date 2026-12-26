import pytest
from fastapi import HTTPException
from sqlalchemy import create_engine, select, func
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.database import Base
from app.models import Tenant, ClauseReview, AuditEvent
from app.routers.collective_agreements import (
    create_agreement, create_chapter, create_clause, create_review,
    list_clauses, list_reviews,
)
from app.schemas import AgreementVersionCreate, AgreementChapterCreate, AgreementClauseCreate, ClauseReviewCreate
from app.security import Principal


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
    _, _, clause = setup_clause(db, tenant)
    reader = principal(tenant, frozenset({"agreement:read"}))
    with pytest.raises(HTTPException) as error:
        create_review(clause.id, ClauseReviewCreate(
            implementation_status="implemented", union_assessment="Хэрэгжсэн",
        ), reader, db)
    assert error.value.status_code == 403
