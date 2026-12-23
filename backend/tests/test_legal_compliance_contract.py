from app.compliance_models import (
    ComplianceFinding, ComplianceRule, ComplianceScan, LegalReviewDecision,
    LegalSource, LegalSourceVersion,
)
from app.main import app


def test_legal_compliance_tables_are_registered():
    assert {
        "legal_sources", "legal_source_versions", "compliance_rules",
        "compliance_scans", "compliance_findings", "legal_review_decisions",
    }.issubset(LegalSource.metadata.tables)


def test_legal_compliance_routes_are_registered():
    paths = set(app.openapi()["paths"])
    assert "/api/v1/legal-compliance/sources" in paths
    assert "/api/v1/legal-compliance/rules" in paths
    assert "/api/v1/legal-compliance/scan" in paths
    assert "/api/v1/legal-compliance/scans/{scan_id}/review" in paths


def test_compliance_records_are_tenant_scoped():
    for model in (LegalSource, LegalSourceVersion, ComplianceRule, ComplianceScan,
                  ComplianceFinding, LegalReviewDecision):
        assert "tenant_id" in model.__table__.columns


def test_scan_endpoint_documents_local_only_rule_engine():
    operation = app.openapi()["paths"]["/api/v1/legal-compliance/scan"]["post"]
    assert "legal:scan" in str(operation)
