from datetime import datetime, timedelta, timezone

import pytest
from fastapi import HTTPException
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session

from app.database import Base
from app.models import Document, DocumentPermission, Tenant
from app.routers.documents import _require_document_permission


@pytest.fixture
def document_acl_context():
    engine = create_engine("sqlite:///:memory:")

    @event.listens_for(engine, "connect")
    def enable_foreign_keys(dbapi_connection, _connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    Base.metadata.create_all(engine)
    with Session(engine) as db:
        tenant = Tenant(name="ACL test", slug="acl-test")
        db.add(tenant)
        db.flush()
        document = Document(
            tenant_id=tenant.id,
            document_id="ACL-001",
            direction="internal",
            subject="ACL test document",
            created_by="owner",
        )
        db.add(document)
        db.flush()
        yield db, tenant, document
    engine.dispose()


def test_active_document_permission_is_accepted(document_acl_context):
    db, tenant, document = document_acl_context
    db.add(DocumentPermission(
        tenant_id=tenant.id,
        document_id=document.id,
        subject="reader",
        permission="read",
        granted_by_subject="owner",
    ))
    db.flush()

    _require_document_permission(db, document.id, tenant.id, "reader", "read")


@pytest.mark.parametrize("state", ["expired", "revoked", "wrong_subject", "wrong_permission"])
def test_inactive_or_mismatched_document_permission_is_denied(document_acl_context, state):
    db, tenant, document = document_acl_context
    values = {
        "tenant_id": tenant.id,
        "document_id": document.id,
        "subject": "reader",
        "permission": "read",
        "granted_by_subject": "owner",
    }
    if state == "expired":
        values["expires_at"] = datetime.now(timezone.utc) - timedelta(minutes=1)
    elif state == "revoked":
        values["revoked_at"] = datetime.now(timezone.utc)
    db.add(DocumentPermission(**values))
    db.flush()

    subject = "someone-else" if state == "wrong_subject" else "reader"
    permission = "download" if state == "wrong_permission" else "read"
    with pytest.raises(HTTPException) as exc:
        _require_document_permission(db, document.id, tenant.id, subject, permission)
    assert exc.value.status_code == 403


def test_cross_tenant_document_permission_is_rejected_by_database(document_acl_context):
    db, _tenant, document = document_acl_context
    other_tenant = Tenant(name="Other tenant", slug="other-acl-tenant")
    db.add(other_tenant)
    db.flush()
    db.add(DocumentPermission(
        tenant_id=other_tenant.id,
        document_id=document.id,
        subject="reader",
        permission="read",
        granted_by_subject="owner",
    ))
    from sqlalchemy.exc import IntegrityError
    with pytest.raises(IntegrityError):
        db.flush()



def test_revoked_creator_read_grant_removes_document_from_visibility(document_acl_context):
    from sqlalchemy import select
    from app.routers.documents import _visible_document_filter
    from app.security import Principal

    db, tenant, document = document_acl_context
    grant = DocumentPermission(
        tenant_id=tenant.id,
        document_id=document.id,
        subject="owner",
        permission="read",
        granted_by_subject="owner",
        revoked_at=datetime.now(timezone.utc),
    )
    db.add(grant)
    db.flush()

    principal = Principal(subject="owner", tenant_id=str(tenant.id), scopes=frozenset({"documents:read"}))
    visible = db.scalar(
        select(Document.id).where(
            Document.tenant_id == tenant.id,
            _visible_document_filter(principal),
        )
    )
    assert visible is None
