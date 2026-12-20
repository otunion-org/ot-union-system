"""Add tenant-scoped dispute commission cases and hearings.

Revision ID: 0002_dispute_commission
Revises: 0001_initial_schema
"""
from alembic import op
import sqlalchemy as sa

revision = "0002_dispute_commission"
down_revision = "0001_initial_schema"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "dispute_cases",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("tenant_id", sa.Uuid(), nullable=False),
        sa.Column("case_number", sa.String(length=60), nullable=False),
        sa.Column("case_type", sa.String(length=24), nullable=False),
        sa.Column("issue_category", sa.String(length=60), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("received_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("deadline_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("assigned_to_subject", sa.String(length=255), nullable=True),
        sa.Column("secure_record_ref", sa.String(length=255), nullable=True),
        sa.Column("created_by_subject", sa.String(length=255), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.ForeignKeyConstraint(["tenant_id"], ["tenants.id"]),
        sa.UniqueConstraint("tenant_id", "case_number", name="uq_dispute_tenant_case_number"),
    )
    op.create_index("ix_dispute_cases_tenant_id", "dispute_cases", ["tenant_id"])
    op.create_index("ix_dispute_case_tenant_status", "dispute_cases", ["tenant_id", "status"])

    op.create_table(
        "dispute_hearings",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("tenant_id", sa.Uuid(), nullable=False),
        sa.Column("case_id", sa.Uuid(), nullable=False),
        sa.Column("hearing_type", sa.String(length=32), nullable=False),
        sa.Column("scheduled_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("location_code", sa.String(length=80), nullable=True),
        sa.Column("status", sa.String(length=24), nullable=False),
        sa.Column("notice_sent_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("agenda_document_ref", sa.String(length=255), nullable=True),
        sa.Column("minutes_document_ref", sa.String(length=255), nullable=True),
        sa.Column("decision_document_ref", sa.String(length=255), nullable=True),
        sa.Column("created_by_subject", sa.String(length=255), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.ForeignKeyConstraint(["tenant_id"], ["tenants.id"]),
        sa.ForeignKeyConstraint(["case_id"], ["dispute_cases.id"]),
    )
    op.create_index("ix_dispute_hearings_tenant_id", "dispute_hearings", ["tenant_id"])
    op.create_index("ix_dispute_hearings_case_id", "dispute_hearings", ["case_id"])
    op.create_index("ix_dispute_hearing_tenant_time", "dispute_hearings", ["tenant_id", "scheduled_at"])


def downgrade() -> None:
    op.drop_index("ix_dispute_hearing_tenant_time", table_name="dispute_hearings")
    op.drop_index("ix_dispute_hearings_case_id", table_name="dispute_hearings")
    op.drop_index("ix_dispute_hearings_tenant_id", table_name="dispute_hearings")
    op.drop_table("dispute_hearings")
    op.drop_index("ix_dispute_case_tenant_status", table_name="dispute_cases")
    op.drop_index("ix_dispute_cases_tenant_id", table_name="dispute_cases")
    op.drop_table("dispute_cases")
