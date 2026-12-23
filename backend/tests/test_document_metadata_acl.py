from app.models import Document, DocumentPermission


def test_document_classification_metadata_has_safe_defaults():
    columns = Document.__table__.c
    assert columns.document_type.default.arg == "general"
    assert columns.classification.default.arg == "internal"
    assert columns.document_type.nullable is False
    assert columns.classification.nullable is False


def test_document_permission_is_tenant_scoped_and_expirable():
    constraints = {
        constraint.name: constraint
        for constraint in DocumentPermission.__table__.constraints
        if constraint.name
    }
    assert "fk_document_permission_document_tenant" in constraints
    assert "ck_document_permission_value" in constraints
    columns = DocumentPermission.__table__.c
    assert columns.subject.nullable is False
    assert columns.granted_by_subject.nullable is False
    assert columns.expires_at.nullable is True
    assert columns.revoked_at.nullable is True
