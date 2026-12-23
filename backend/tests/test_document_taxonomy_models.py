import uuid
from sqlalchemy import create_engine, inspect
from sqlalchemy.orm import Session
from app.database import Base
from app.models import DocumentCategory, DocumentNumberSequence, Tenant

def test_document_taxonomy_and_number_sequence_are_tenant_scoped():
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    tenant_id = uuid.uuid4()
    with Session(engine) as session:
        session.add(Tenant(id=tenant_id, name="OT UNION", slug="ot-union-test"))
        session.flush()
        session.add(DocumentCategory(tenant_id=tenant_id, code="COR",
            name_mn="Албан харилцаа", description="Ирсэн болон явуулсан албан бичиг",
            default_confidentiality="internal", vocabulary_version="proposal-1"))
        session.add(DocumentNumberSequence(tenant_id=tenant_id, year=2026,
            direction="IN", category_code="COR", next_value=1))
        session.commit()
    tables = inspect(engine).get_table_names()
    assert "document_categories" in tables
    assert "document_number_sequences" in tables
