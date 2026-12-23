"""Create auditable member engagement event ledger.

Revision ID: 0017_member_engagement_events
Revises: 0016_circle_user_assignments
"""
from alembic import op
import sqlalchemy as sa

revision = "0017_member_engagement_events"
down_revision = "0016_circle_user_assignments"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "engagement_events",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("tenant_id", sa.Uuid(), nullable=False),
        sa.Column("member_id", sa.Uuid(), nullable=False),
        sa.Column("event_type", sa.String(length=40), nullable=False),
        sa.Column("source", sa.String(length=40), nullable=False),
        sa.Column("source_event_ref", sa.String(length=160), nullable=False),
        sa.Column("occurred_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("status", sa.String(length=16), nullable=False, server_default="pending"),
        sa.Column("points_awarded", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("rule_version", sa.String(length=40), nullable=True),
        sa.Column("evidence_ref", sa.String(length=255), nullable=True),
        sa.Column("reviewed_by_subject", sa.String(length=255), nullable=True),
        sa.Column("reviewed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("review_note", sa.String(length=500), nullable=True),
        sa.Column("created_by_subject", sa.String(length=255), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("status IN ('pending', 'approved', 'rejected')", name="ck_engagement_event_status"),
        sa.CheckConstraint("points_awarded >= 0", name="ck_engagement_event_points_nonnegative"),
        sa.CheckConstraint(
            "(status = 'pending' AND reviewed_at IS NULL AND reviewed_by_subject IS NULL) OR "
            "(status IN ('approved', 'rejected') AND reviewed_at IS NOT NULL AND reviewed_by_subject IS NOT NULL)",
            name="ck_engagement_event_review_complete",
        ),
        sa.ForeignKeyConstraint(["tenant_id", "member_id"], ["members.tenant_id", "members.id"], name="fk_engagement_event_member_tenant"),
        sa.ForeignKeyConstraint(["tenant_id"], ["tenants.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("tenant_id", "source", "source_event_ref", name="uq_engagement_source_event"),
    )
    op.create_index("ix_engagement_member_period", "engagement_events", ["tenant_id", "member_id", "occurred_at"])
    op.create_index("ix_engagement_review_queue", "engagement_events", ["tenant_id", "status", "created_at"])


def downgrade() -> None:
    op.drop_index("ix_engagement_review_queue", table_name="engagement_events")
    op.drop_index("ix_engagement_member_period", table_name="engagement_events")
    op.drop_table("engagement_events")
