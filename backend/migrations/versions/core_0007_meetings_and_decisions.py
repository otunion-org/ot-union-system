"""Add tenant-scoped meetings and decisions.

Revision ID: 0007_meetings_and_decisions
"""
from alembic import op
import sqlalchemy as sa

revision = "core_0007_meetings_and_decisions"
down_revision = "core_0006_document_number_sequences"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "meetings",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("tenant_id", sa.Uuid(), nullable=False),
        sa.Column("title", sa.String(length=240), nullable=False),
        sa.Column("meeting_type", sa.String(length=32), nullable=False),
        sa.Column("starts_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("location", sa.String(length=180), nullable=True),
        sa.Column("agenda", sa.String(length=5000), nullable=False),
        sa.Column("status", sa.String(length=24), nullable=False, server_default="planned"),
        sa.Column("created_by", sa.String(length=255), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["tenant_id"], ["tenants.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("tenant_id", "id", name="uq_meeting_tenant_id_id"),
    )
    op.create_index("ix_meetings_tenant_id", "meetings", ["tenant_id"])
    op.create_index("ix_meeting_tenant_date", "meetings", ["tenant_id", "starts_at"])
    op.create_table(
        "meeting_decisions",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("tenant_id", sa.Uuid(), nullable=False),
        sa.Column("meeting_id", sa.Uuid(), nullable=False),
        sa.Column("decision_text", sa.String(length=3000), nullable=False),
        sa.Column("owner_subject", sa.String(length=255), nullable=False),
        sa.Column("responsible_unit", sa.String(length=160), nullable=True),
        sa.Column("due_date", sa.Date(), nullable=True),
        sa.Column("status", sa.String(length=24), nullable=False, server_default="open"),
        sa.Column("created_by", sa.String(length=255), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["tenant_id"], ["tenants.id"]),
        sa.ForeignKeyConstraint(
            ["tenant_id", "meeting_id"], ["meetings.tenant_id", "meetings.id"],
            name="fk_meeting_decision_tenant_meeting",
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_meeting_decisions_tenant_id", "meeting_decisions", ["tenant_id"])
    op.create_index("ix_meeting_decisions_meeting_id", "meeting_decisions", ["meeting_id"])
    op.create_index(
        "ix_meeting_decision_tenant_status_due", "meeting_decisions",
        ["tenant_id", "status", "due_date"],
    )


def downgrade() -> None:
    op.drop_index("ix_meeting_decision_tenant_status_due", table_name="meeting_decisions")
    op.drop_index("ix_meeting_decisions_meeting_id", table_name="meeting_decisions")
    op.drop_index("ix_meeting_decisions_tenant_id", table_name="meeting_decisions")
    op.drop_table("meeting_decisions")
    op.drop_index("ix_meeting_tenant_date", table_name="meetings")
    op.drop_index("ix_meetings_tenant_id", table_name="meetings")
    op.drop_table("meetings")
