"""Restore legal and innovation records after the unified platform migration chain.

Revision ID: 0013_legacy_workspace_records
Revises: 0012_collective_agreement
"""
from alembic import op
import sqlalchemy as sa

revision = "core_0013_legacy_workspace_records"
down_revision = "core_0012_collective_agreement"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "legal_records",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("tenant_id", sa.Uuid(), nullable=False),
        sa.Column("form_code", sa.String(24), nullable=False),
        sa.Column("form_name", sa.String(200), nullable=False),
        sa.Column("case_number", sa.String(80), nullable=True),
        sa.Column("status", sa.String(40), server_default="new", nullable=False),
        sa.Column("payload", sa.JSON(), server_default=sa.text("'{}'"), nullable=False),
        sa.Column("due_date", sa.DateTime(timezone=True), nullable=True),
        sa.Column("deadline_approval", sa.String(32), server_default="pending", nullable=False),
        sa.Column("approved_by", sa.String(255), nullable=True),
        sa.Column("approved_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_by", sa.String(255), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["tenant_id"], ["tenants.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_legal_records_tenant_id", "legal_records", ["tenant_id"])
    op.create_index("ix_legal_records_case_number", "legal_records", ["case_number"])
    op.create_index("ix_legal_tenant_code_created", "legal_records", ["tenant_id", "form_code", "created_at"])
    op.create_index("ix_legal_tenant_case", "legal_records", ["tenant_id", "case_number"])

    op.create_table(
        "innovation_records",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("tenant_id", sa.Uuid(), nullable=False),
        sa.Column("module_key", sa.String(40), nullable=False),
        sa.Column("title", sa.String(240), nullable=False),
        sa.Column("status", sa.String(40), server_default="new", nullable=False),
        sa.Column("due_date", sa.DateTime(timezone=True), nullable=True),
        sa.Column("payload", sa.JSON(), server_default=sa.text("'{}'"), nullable=False),
        sa.Column("created_by", sa.String(255), nullable=False),
        sa.Column("updated_by", sa.String(255), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["tenant_id"], ["tenants.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_innovation_records_tenant_id", "innovation_records", ["tenant_id"])
    op.create_index("ix_innovation_tenant_module_created", "innovation_records", ["tenant_id", "module_key", "created_at"])
    op.create_index("ix_innovation_tenant_status", "innovation_records", ["tenant_id", "status"])


def downgrade() -> None:
    op.drop_index("ix_innovation_tenant_status", table_name="innovation_records")
    op.drop_index("ix_innovation_tenant_module_created", table_name="innovation_records")
    op.drop_index("ix_innovation_records_tenant_id", table_name="innovation_records")
    op.drop_table("innovation_records")
    op.drop_index("ix_legal_tenant_case", table_name="legal_records")
    op.drop_index("ix_legal_tenant_code_created", table_name="legal_records")
    op.drop_index("ix_legal_records_case_number", table_name="legal_records")
    op.drop_index("ix_legal_records_tenant_id", table_name="legal_records")
    op.drop_table("legal_records")
