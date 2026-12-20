"""Add separate statutory deadline events for dispute cases.

Revision ID: 0004_dispute_deadline_events
Revises: 0003_governance_meetings
"""
from alembic import op
import sqlalchemy as sa

revision = "0004_dispute_deadline_events"
down_revision = "0003_governance_meetings"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "dispute_deadline_events",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("tenant_id", sa.Uuid(), nullable=False),
        sa.Column("case_id", sa.Uuid(), nullable=False),
        sa.Column("event_type", sa.String(length=48), nullable=False),
        sa.Column("legal_basis", sa.String(length=120), nullable=False),
        sa.Column("trigger_received_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("due_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("due_date_verified_by", sa.String(length=255), nullable=False),
        sa.Column("due_date_verification_ref", sa.String(length=255), nullable=True),
        sa.Column("status", sa.String(length=24), nullable=False),
        sa.Column("filed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("filing_document_ref", sa.String(length=255), nullable=True),
        sa.Column("created_by_subject", sa.String(length=255), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.ForeignKeyConstraint(["tenant_id"], ["tenants.id"]),
        sa.ForeignKeyConstraint(["case_id"], ["dispute_cases.id"]),
        sa.UniqueConstraint("tenant_id", "case_id", "event_type", name="uq_dispute_case_deadline_event"),
    )
    op.create_index("ix_dispute_deadline_events_tenant_id", "dispute_deadline_events", ["tenant_id"])
    op.create_index("ix_dispute_deadline_events_case_id", "dispute_deadline_events", ["case_id"])
    op.create_index("ix_dispute_deadline_tenant_due", "dispute_deadline_events", ["tenant_id", "due_at"])
    op.create_index("ix_dispute_deadline_tenant_status", "dispute_deadline_events", ["tenant_id", "status"])


def downgrade() -> None:
    op.drop_index("ix_dispute_deadline_tenant_status", table_name="dispute_deadline_events")
    op.drop_index("ix_dispute_deadline_tenant_due", table_name="dispute_deadline_events")
    op.drop_index("ix_dispute_deadline_events_case_id", table_name="dispute_deadline_events")
    op.drop_index("ix_dispute_deadline_events_tenant_id", table_name="dispute_deadline_events")
    op.drop_table("dispute_deadline_events")
