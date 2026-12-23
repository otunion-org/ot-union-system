from app.document_models import (
    Document, DocumentAccessGrant, DocumentCategory, DocumentVersion, DocumentWorkflowEvent,
)
from app.main import app


def test_document_tables_are_registered():
    assert {
        "document_categories",
        "documents",
        "document_versions",
        "document_access_grants",
        "document_workflow_events",
    }.issubset(Document.metadata.tables)


def test_document_api_routes_are_registered():
    paths = {route.path for route in app.routes}
    assert "/api/v1/documents" in paths
    assert "/api/v1/documents/{document_id}/versions" in paths
    assert "/api/v1/documents/{document_id}/versions/{version_id}/download" in paths
    assert "/api/v1/documents/{document_id}/workflow" in paths
    assert "/api/v1/documents/{document_id}/workflow-history" in paths
    assert "/api/v1/documents/alerts/retention-due" in paths


def test_private_document_models_are_tenant_scoped():
    for model in (Document, DocumentCategory, DocumentVersion, DocumentAccessGrant, DocumentWorkflowEvent):
        assert "tenant_id" in model.__table__.columns
