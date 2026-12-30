"""Add tenant-scoped collective agreement tracking."""
from alembic import op
import sqlalchemy as sa

revision = "core_0012_collective_agreement"
down_revision = "core_0011_meeting_minutes"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table("agreement_versions",
        sa.Column("id", sa.Uuid(), nullable=False), sa.Column("tenant_id", sa.Uuid(), nullable=False),
        sa.Column("title", sa.String(240), nullable=False), sa.Column("term_start", sa.Date(), nullable=False),
        sa.Column("term_end", sa.Date(), nullable=False), sa.Column("signed_at", sa.Date(), nullable=True),
        sa.Column("source_document_id", sa.Uuid(), nullable=True), sa.Column("source_sha256", sa.String(64), nullable=True),
        sa.Column("source_review_status", sa.String(32), nullable=False, server_default="needs_visual_verification"),
        sa.Column("created_by", sa.String(255), nullable=False), sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["tenant_id"], ["tenants.id"]),
        sa.ForeignKeyConstraint(["tenant_id", "source_document_id"], ["document_records.tenant_id", "document_records.id"], name="fk_agreement_source_document"),
        sa.PrimaryKeyConstraint("id"), sa.UniqueConstraint("tenant_id", "id", name="uq_agreement_version_tenant_id"),
        sa.UniqueConstraint("tenant_id", "title", "term_start", name="uq_agreement_version_tenant_title_start"))
    op.create_index("ix_agreement_versions_tenant", "agreement_versions", ["tenant_id"])
    op.create_table("agreement_chapters",
        sa.Column("id", sa.Uuid(), nullable=False), sa.Column("tenant_id", sa.Uuid(), nullable=False),
        sa.Column("agreement_version_id", sa.Uuid(), nullable=False), sa.Column("chapter_number", sa.Integer(), nullable=False),
        sa.Column("title_mn", sa.String(300), nullable=False), sa.ForeignKeyConstraint(["tenant_id"], ["tenants.id"]),
        sa.ForeignKeyConstraint(["tenant_id", "agreement_version_id"], ["agreement_versions.tenant_id", "agreement_versions.id"], name="fk_agreement_chapter_version"),
        sa.PrimaryKeyConstraint("id"), sa.UniqueConstraint("tenant_id", "agreement_version_id", "chapter_number", name="uq_agreement_chapter_number"))
    op.create_index("ix_agreement_chapters_tenant", "agreement_chapters", ["tenant_id"])
    op.create_table("agreement_clauses",
        sa.Column("id", sa.Uuid(), nullable=False), sa.Column("tenant_id", sa.Uuid(), nullable=False),
        sa.Column("agreement_version_id", sa.Uuid(), nullable=False), sa.Column("chapter_id", sa.Uuid(), nullable=False),
        sa.Column("clause_number", sa.String(20), nullable=False), sa.Column("text_mn", sa.Text(), nullable=False),
        sa.Column("source_page_start", sa.Integer(), nullable=True), sa.Column("source_page_end", sa.Integer(), nullable=True),
        sa.Column("source_review_status", sa.String(32), nullable=False, server_default="needs_visual_verification"),
        sa.Column("approved_at", sa.DateTime(timezone=True), nullable=True), sa.Column("approved_by", sa.String(255), nullable=True),
        sa.ForeignKeyConstraint(["tenant_id"], ["tenants.id"]),
        sa.ForeignKeyConstraint(["tenant_id", "agreement_version_id"], ["agreement_versions.tenant_id", "agreement_versions.id"], name="fk_agreement_clause_version"),
        sa.ForeignKeyConstraint(["tenant_id", "chapter_id"], ["agreement_chapters.tenant_id", "agreement_chapters.id"], name="fk_agreement_clause_chapter"),
        sa.PrimaryKeyConstraint("id"), sa.UniqueConstraint("tenant_id", "agreement_version_id", "clause_number", name="uq_agreement_clause_number"))
    op.create_index("ix_agreement_clauses_tenant_chapter", "agreement_clauses", ["tenant_id", "chapter_id"])
    op.create_table("clause_obligations",
        sa.Column("id", sa.Uuid(), nullable=False), sa.Column("tenant_id", sa.Uuid(), nullable=False), sa.Column("clause_id", sa.Uuid(), nullable=False),
        sa.Column("responsible_party", sa.String(24), nullable=False), sa.Column("responsible_unit", sa.String(160), nullable=True),
        sa.Column("obligation_summary", sa.String(2000), nullable=False), sa.Column("deadline_type", sa.String(24), nullable=False, server_default="none"),
        sa.Column("due_date", sa.Date(), nullable=True), sa.Column("created_by", sa.String(255), nullable=False), sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["tenant_id"], ["tenants.id"]), sa.ForeignKeyConstraint(["tenant_id", "clause_id"], ["agreement_clauses.tenant_id", "agreement_clauses.id"], name="fk_clause_obligation_clause"), sa.PrimaryKeyConstraint("id"))
    op.create_index("ix_clause_obligations_tenant_clause", "clause_obligations", ["tenant_id", "clause_id"])
    op.create_table("clause_reviews",
        sa.Column("id", sa.Uuid(), nullable=False), sa.Column("tenant_id", sa.Uuid(), nullable=False), sa.Column("clause_id", sa.Uuid(), nullable=False),
        sa.Column("implementation_status", sa.String(32), nullable=False), sa.Column("review_period_start", sa.Date(), nullable=True), sa.Column("review_period_end", sa.Date(), nullable=True),
        sa.Column("union_assessment", sa.String(5000), nullable=False), sa.Column("employer_response", sa.String(5000), nullable=True),
        sa.Column("reviewed_by", sa.String(255), nullable=False), sa.Column("reviewed_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["tenant_id"], ["tenants.id"]), sa.ForeignKeyConstraint(["tenant_id", "clause_id"], ["agreement_clauses.tenant_id", "agreement_clauses.id"], name="fk_clause_review_clause"), sa.PrimaryKeyConstraint("id"))
    op.create_index("ix_clause_reviews_tenant_clause_date", "clause_reviews", ["tenant_id", "clause_id", "reviewed_at"])
    op.create_table("clause_evidence_links",
        sa.Column("id", sa.Uuid(), nullable=False), sa.Column("tenant_id", sa.Uuid(), nullable=False), sa.Column("clause_review_id", sa.Uuid(), nullable=False),
        sa.Column("document_id", sa.Uuid(), nullable=False), sa.Column("evidence_type", sa.String(32), nullable=False), sa.Column("description", sa.String(1000), nullable=True),
        sa.Column("added_by", sa.String(255), nullable=False), sa.Column("added_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["tenant_id"], ["tenants.id"]), sa.ForeignKeyConstraint(["tenant_id", "clause_review_id"], ["clause_reviews.tenant_id", "clause_reviews.id"], name="fk_clause_evidence_review"),
        sa.ForeignKeyConstraint(["tenant_id", "document_id"], ["document_records.tenant_id", "document_records.id"], name="fk_clause_evidence_document"), sa.PrimaryKeyConstraint("id"))
    op.create_index("ix_clause_evidence_tenant_review", "clause_evidence_links", ["tenant_id", "clause_review_id"])


def downgrade() -> None:
    op.drop_index("ix_clause_evidence_tenant_review", table_name="clause_evidence_links")
    op.drop_table("clause_evidence_links")
    op.drop_index("ix_clause_reviews_tenant_clause_date", table_name="clause_reviews")
    op.drop_table("clause_reviews")
    op.drop_index("ix_clause_obligations_tenant_clause", table_name="clause_obligations")
    op.drop_table("clause_obligations")
    op.drop_index("ix_agreement_clauses_tenant_chapter", table_name="agreement_clauses")
    op.drop_table("agreement_clauses")
    op.drop_index("ix_agreement_chapters_tenant", table_name="agreement_chapters")
    op.drop_table("agreement_chapters")
    op.drop_index("ix_agreement_versions_tenant", table_name="agreement_versions")
    op.drop_table("agreement_versions")
