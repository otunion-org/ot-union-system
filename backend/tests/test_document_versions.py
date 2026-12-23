import uuid

from app.models import DocumentVersion


def test_document_version_model_has_tenant_scoped_immutable_version_identity():
    constraints = {
        constraint.name: constraint
        for constraint in DocumentVersion.__table__.constraints
        if constraint.name
    }

    assert "uq_document_version_number" in constraints
    assert "uq_document_version_storage_key" in constraints
    assert "fk_document_version_document_tenant" in constraints
    assert DocumentVersion.__table__.c.version_number.nullable is False
    assert DocumentVersion.__table__.c.sha256.type.length == 64
    assert DocumentVersion.__table__.c.storage_key.type.length == 512


def test_document_version_model_uses_uuid_document_reference():
    column = DocumentVersion.__table__.c.document_id
    assert column.nullable is False
    assert column.type.python_type is uuid.UUID
