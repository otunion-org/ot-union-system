"""Add legal source library and compliance scanning.

Revision ID: 0004_legal_compliance
"""
from alembic import op
import sqlalchemy as sa

revision = "0004_legal_compliance"
down_revision = "0003_document_management"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table("legal_sources",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("tenant_id", sa.Uuid(), nullable=False),
        sa.Column("code", sa.String(60), nullable=False),
        sa.Column("title", sa.String(240), nullable=False),
        sa.Column("source_url", sa.String(1000)),
        sa.Column("jurisdiction", sa.String(80), nullable=False),
        sa.Column("effective_from", sa.DateTime(timezone=True)),
        sa.Column("effective_to", sa.DateTime(timezone=True)),
        sa.Column("is_verified", sa.Boolean(), nullable=False),
        sa.Column("verified_at", sa.DateTime(timezone=True)),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["tenant_id"], ["tenants.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("tenant_id", "code", name="uq_legal_source_tenant_code"))
    op.create_index("ix_legal_sources_tenant_id", "legal_sources", ["tenant_id"])
    op.create_table("legal_source_versions",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("tenant_id", sa.Uuid(), nullable=False),
        sa.Column("source_id", sa.Uuid(), nullable=False),
        sa.Column("version_number", sa.Integer(), nullable=False),
        sa.Column("citation", sa.String(240), nullable=False),
        sa.Column("summary", sa.Text()),
        sa.Column("effective_from", sa.DateTime(timezone=True)),
        sa.Column("effective_to", sa.DateTime(timezone=True)),
        sa.Column("recorded_by", sa.String(255), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["tenant_id"], ["tenants.id"]),
        sa.ForeignKeyConstraint(["source_id"], ["legal_sources.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("source_id", "version_number", name="uq_legal_source_version"))
    op.create_index("ix_legal_source_versions_tenant_id", "legal_source_versions", ["tenant_id"])
    op.create_index("ix_legal_source_versions_source_id", "legal_source_versions", ["source_id"])
    op.create_table("compliance_rules",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("tenant_id", sa.Uuid(), nullable=False),
        sa.Column("source_id", sa.Uuid()),
        sa.Column("code", sa.String(60), nullable=False),
        sa.Column("title", sa.String(240), nullable=False),
        sa.Column("article_reference", sa.String(160)),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("severity", sa.String(12), nullable=False),
        sa.Column("check_type", sa.String(24), nullable=False),
        sa.Column("patterns_json", sa.Text(), nullable=False),
        sa.Column("remediation", sa.Text()),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["tenant_id"], ["tenants.id"]),
        sa.ForeignKeyConstraint(["source_id"], ["legal_sources.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("tenant_id", "code", name="uq_compliance_rule_tenant_code"))
    op.create_index("ix_compliance_rules_tenant_id", "compliance_rules", ["tenant_id"])
    op.create_index("ix_compliance_rules_source_id", "compliance_rules", ["source_id"])
    op.create_table("compliance_scans",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("tenant_id", sa.Uuid(), nullable=False),
        sa.Column("document_id", sa.Uuid()),
        sa.Column("document_version_id", sa.Uuid()),
        sa.Column("input_sha256", sa.String(64), nullable=False),
        sa.Column("status", sa.String(12), nullable=False),
        sa.Column("rules_checked", sa.Integer(), nullable=False),
        sa.Column("engine_version", sa.String(40), nullable=False),
        sa.Column("scanned_by", sa.String(255), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["tenant_id"], ["tenants.id"]),
        sa.ForeignKeyConstraint(["document_id"], ["documents.id"]),
        sa.ForeignKeyConstraint(["document_version_id"], ["document_versions.id"]),
        sa.PrimaryKeyConstraint("id"))
    op.create_index("ix_compliance_scans_tenant_id", "compliance_scans", ["tenant_id"])
    op.create_index("ix_compliance_scans_document_id", "compliance_scans", ["document_id"])
    op.create_index("ix_compliance_scans_tenant_created", "compliance_scans", ["tenant_id", "created_at"])
    op.create_table("compliance_findings",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("tenant_id", sa.Uuid(), nullable=False),
        sa.Column("scan_id", sa.Uuid(), nullable=False),
        sa.Column("rule_id", sa.Uuid(), nullable=False),
        sa.Column("severity", sa.String(12), nullable=False),
        sa.Column("finding_code", sa.String(60), nullable=False),
        sa.Column("message", sa.Text(), nullable=False),
        sa.Column("evidence_excerpt", sa.String(1000)),
        sa.Column("remediation", sa.Text()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["tenant_id"], ["tenants.id"]),
        sa.ForeignKeyConstraint(["scan_id"], ["compliance_scans.id"]),
        sa.ForeignKeyConstraint(["rule_id"], ["compliance_rules.id"]),
        sa.PrimaryKeyConstraint("id"))
    op.create_index("ix_compliance_findings_tenant_id", "compliance_findings", ["tenant_id"])
    op.create_index("ix_compliance_findings_scan_id", "compliance_findings", ["scan_id"])
    op.create_index("ix_compliance_findings_rule_id", "compliance_findings", ["rule_id"])
    op.create_table("legal_review_decisions",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("tenant_id", sa.Uuid(), nullable=False),
        sa.Column("scan_id", sa.Uuid(), nullable=False),
        sa.Column("reviewer_subject", sa.String(255), nullable=False),
        sa.Column("decision", sa.String(24), nullable=False),
        sa.Column("comment", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["tenant_id"], ["tenants.id"]),
        sa.ForeignKeyConstraint(["scan_id"], ["compliance_scans.id"]),
        sa.PrimaryKeyConstraint("id"))
    op.create_index("ix_legal_review_decisions_tenant_id", "legal_review_decisions", ["tenant_id"])
    op.create_index("ix_legal_review_decisions_scan_id", "legal_review_decisions", ["scan_id"])


def downgrade() -> None:
    op.drop_index("ix_legal_review_decisions_scan_id", table_name="legal_review_decisions")
    op.drop_index("ix_legal_review_decisions_tenant_id", table_name="legal_review_decisions")
    op.drop_table("legal_review_decisions")
    op.drop_index("ix_compliance_findings_rule_id", table_name="compliance_findings")
    op.drop_index("ix_compliance_findings_scan_id", table_name="compliance_findings")
    op.drop_index("ix_compliance_findings_tenant_id", table_name="compliance_findings")
    op.drop_table("compliance_findings")
    op.drop_index("ix_compliance_scans_tenant_created", table_name="compliance_scans")
    op.drop_index("ix_compliance_scans_document_id", table_name="compliance_scans")
    op.drop_index("ix_compliance_scans_tenant_id", table_name="compliance_scans")
    op.drop_table("compliance_scans")
    op.drop_index("ix_compliance_rules_source_id", table_name="compliance_rules")
    op.drop_index("ix_compliance_rules_tenant_id", table_name="compliance_rules")
    op.drop_table("compliance_rules")
    op.drop_index("ix_legal_source_versions_source_id", table_name="legal_source_versions")
    op.drop_index("ix_legal_source_versions_tenant_id", table_name="legal_source_versions")
    op.drop_table("legal_source_versions")
    op.drop_index("ix_legal_sources_tenant_id", table_name="legal_sources")
    op.drop_table("legal_sources")
