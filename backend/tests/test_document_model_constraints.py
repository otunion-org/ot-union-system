from app.models import DocumentRecord, DocumentVersion


def test_document_versions_enforce_matching_tenant_and_parent_document():
    constraints = [
        constraint
        for constraint in DocumentVersion.__table__.foreign_key_constraints
        if constraint.name == "fk_document_version_tenant_document"
    ]
    assert len(constraints) == 1
    constraint = constraints[0]
    assert [column.name for column in constraint.columns] == ["tenant_id", "document_id"]
    assert [element.column.name for element in constraint.elements] == ["tenant_id", "id"]
    assert constraint.elements[0].column.table is DocumentRecord.__table__
    assert constraint.elements[1].column.table is DocumentRecord.__table__


def test_document_id_and_tenant_pair_is_unique_for_composite_foreign_key():
    unique_pairs = {
        tuple(column.name for column in constraint.columns)
        for constraint in DocumentRecord.__table__.constraints
        if constraint.__class__.__name__ == "UniqueConstraint"
    }
    assert ("tenant_id", "id") in unique_pairs
