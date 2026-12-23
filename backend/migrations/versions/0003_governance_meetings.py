"""Add internal governance meetings and decisions.

Revision ID: 0003_governance_meetings
Revises: 0002_dispute_commission
"""
from alembic import op
import sqlalchemy as sa

revision = "0003_governance_meetings"
down_revision = "0002_dispute_commission"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "governance_meetings",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("tenant_id", sa.Uuid(), nullable=False),
        sa.Column("meeting_number", sa.String(length=60), nullable=False),
        sa.Column("meeting_type", sa.String(length=32), nullable=False),
        sa.Column("convening_body", sa.String(length=120), nullable=False),
        sa.Column("title", sa.String(length=240), nullable=False),
        sa.Column("scheduled_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("held_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("status", sa.String(length=24), nullable=False),
        sa.Column("authority_basis_ref", sa.String(length=255), nullable=True),
        sa.Column("agenda_document_ref", sa.String(length=255), nullable=True),
        sa.Column("minutes_document_ref", sa.String(length=255), nullable=True),
        sa.Column("created_by_subject", sa.String(length=255), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.ForeignKeyConstraint(["tenant_id"], ["tenants.id"]),
        sa.UniqueConstraint("tenant_id", "meeting_number", name="uq_governance_meeting_number"),
        sa.UniqueConstraint("tenant_id", "id", name="uq_governance_meeting_tenant_id"),
    )
    op.create_index("ix_governance_meetings_tenant_id", "governance_meetings", ["tenant_id"])
    op.create_index("ix_governance_meeting_tenant_time", "governance_meetings", ["tenant_id", "scheduled_at"])
    op.create_index("ix_governance_meeting_tenant_type", "governance_meetings", ["tenant_id", "meeting_type"])

    op.create_table(
        "governance_decisions",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("tenant_id", sa.Uuid(), nullable=False),
        sa.Column("meeting_id", sa.Uuid(), nullable=False),
        sa.Column("decision_number", sa.String(length=60), nullable=False),
        sa.Column("decision_type", sa.String(length=32), nullable=False),
        sa.Column("title", sa.String(length=240), nullable=False),
        sa.Column("resolution_summary", sa.String(length=1200), nullable=False),
        sa.Column("authority_basis_ref", sa.String(length=255), nullable=True),
        sa.Column("effect_scope", sa.String(length=32), nullable=False),
        sa.Column("responsible_subject", sa.String(length=255), nullable=True),
        sa.Column("due_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("status", sa.String(length=24), nullable=False),
        sa.Column("decision_document_ref", sa.String(length=255), nullable=True),
        sa.Column("created_by_subject", sa.String(length=255), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.ForeignKeyConstraint(["tenant_id"], ["tenants.id"]),
        sa.ForeignKeyConstraint(
            ["tenant_id", "meeting_id"],
            ["governance_meetings.tenant_id", "governance_meetings.id"],
            name="fk_governance_decision_meeting_tenant",
        ),
        sa.UniqueConstraint("tenant_id", "decision_number", name="uq_governance_decision_number"),
        sa.UniqueConstraint("tenant_id", "id", name="uq_governance_decision_tenant_id"),
    )
    op.create_index("ix_governance_decisions_tenant_id", "governance_decisions", ["tenant_id"])
    op.create_index("ix_governance_decisions_meeting_id", "governance_decisions", ["meeting_id"])
    op.create_index("ix_governance_decision_tenant_meeting", "governance_decisions", ["tenant_id", "meeting_id"])

    op.create_table(
        "governance_attendance",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("tenant_id", sa.Uuid(), nullable=False),
        sa.Column("meeting_id", sa.Uuid(), nullable=False),
        sa.Column("participant_subject", sa.String(length=255), nullable=False),
        sa.Column("participant_role", sa.String(length=80), nullable=False),
        sa.Column("attendance_status", sa.String(length=24), nullable=False),
        sa.Column("recorded_by_subject", sa.String(length=255), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.ForeignKeyConstraint(["tenant_id"], ["tenants.id"]),
        sa.ForeignKeyConstraint(
            ["tenant_id", "meeting_id"],
            ["governance_meetings.tenant_id", "governance_meetings.id"],
            name="fk_governance_attendance_meeting_tenant",
        ),
        sa.UniqueConstraint("tenant_id", "meeting_id", "participant_subject", name="uq_governance_attendance_person"),
    )
    op.create_index("ix_governance_attendance_tenant_id", "governance_attendance", ["tenant_id"])
    op.create_index("ix_governance_attendance_meeting_id", "governance_attendance", ["meeting_id"])
    op.create_index("ix_governance_attendance_meeting", "governance_attendance", ["tenant_id", "meeting_id"])


def downgrade() -> None:
    op.drop_index("ix_governance_attendance_meeting", table_name="governance_attendance")
    op.drop_index("ix_governance_attendance_meeting_id", table_name="governance_attendance")
    op.drop_index("ix_governance_attendance_tenant_id", table_name="governance_attendance")
    op.drop_table("governance_attendance")
    op.drop_index("ix_governance_decision_tenant_meeting", table_name="governance_decisions")
    op.drop_index("ix_governance_decisions_meeting_id", table_name="governance_decisions")
    op.drop_index("ix_governance_decisions_tenant_id", table_name="governance_decisions")
    op.drop_table("governance_decisions")
    op.drop_index("ix_governance_meeting_tenant_type", table_name="governance_meetings")
    op.drop_index("ix_governance_meeting_tenant_time", table_name="governance_meetings")
    op.drop_index("ix_governance_meetings_tenant_id", table_name="governance_meetings")
    op.drop_table("governance_meetings")
