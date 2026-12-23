from sqlalchemy import create_engine, event, select
from sqlalchemy.orm import Session

from app.database import Base
from app.models import Document, DocumentPermission, Tenant
from app.routers.documents import _grant_creator_permissions


def test_new_document_creator_receives_all_four_permissions():
    engine = create_engine("sqlite:///:memory:")

    @event.listens_for(engine, "connect")
    def enable_foreign_keys(dbapi_connection, _connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    Base.metadata.create_all(engine)
    try:
        with Session(engine) as db:
            tenant = Tenant(name="Creator ACL test", slug="creator-acl-test")
            db.add(tenant)
            db.flush()
            document = Document(
                tenant_id=tenant.id,
                document_id="CREATOR-001",
                direction="internal",
                subject="Creator permission test",
                created_by="creator-subject",
            )
            db.add(document)
            db.flush()
            _grant_creator_permissions(db, document, "creator-subject")
            db.flush()
            permissions = set(db.scalars(select(DocumentPermission.permission).where(
                DocumentPermission.tenant_id == tenant.id,
                DocumentPermission.document_id == document.id,
                DocumentPermission.subject == "creator-subject",
            )).all())
            assert permissions == {"read", "write", "approve", "download"}
    finally:
        engine.dispose()
