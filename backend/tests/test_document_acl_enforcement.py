import uuid
from datetime import datetime, timedelta, timezone

import pytest
from fastapi import HTTPException

from app.models import Document, DocumentPermission, Tenant
from app.routers.documents import _require_document_permission


@pytest.fixture
def document_acl_context(isolated_db):
    tenant = Tenant(name="ACL test", slug="acl-test")
    isolated_db.add(tenant)
    isolated_db.flush()
    document = Document(
        tenant_id=tenant.id,
        document_id="ACL-001",
        direction="internal",
        subject="ACL test document",
        created_by="owner",
    )
    isolated_db.add(document)
    isolated_db.flush()
    return isolated_db, tenant, document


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


def test_document_permission_lookup_is_tenant_scoped(document_acl_context):
    db, tenant, document = document_acl_context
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
    # The composite FK intentionally rejects cross-tenant document grants.
    from sqlalchemy.exc import IntegrityError
    with pytest.raises(IntegrityError):
        db.flush()
