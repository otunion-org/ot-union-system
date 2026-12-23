"""Add auditable membership exit requests.

Revision ID: 0018_membership_exit_requests
Revises: 0017_member_engagement_events
"""
from alembic import op
import sqlalchemy as sa

revision = "0018_membership_exit_requests"
down_revision = "0017_member_engagement_events"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "membership_exit_requests",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("tenant_id", sa.Uuid(), nullable=False),
        sa.Column("member_id", sa.Uuid(), nullable=False),
        sa.Column("reason", sa.String(length=1000), nullable=False),
        sa.Column("status", sa.String(length=32), server_default="pending", nullable=False),
        sa.Column("requested_by_subject", sa.String(length=255), nullable=False),
        sa.Column("reviewed_by_subject", sa.String(length=255), nullable=True),
        sa.Column("reviewed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("review_note", sa.String(length=500), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("status IN ('pending', 'approved_pending_hub_sync', 'rejected', 'withdrawn', 'hub_synced')", name="ck_exit_request_status"),
        sa.ForeignKeyConstraint(["tenant_id", "member_id"], ["members.tenant_id", "members.id"], name="fk_exit_request_member_tenant"),
        sa.ForeignKeyConstraint(["tenant_id"], ["tenants.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_exit_request_tenant_status", "membership_exit_requests", ["tenant_id", "status", "created_at"])
    op.create_index("ix_membership_exit_requests_tenant_id", "membership_exit_requests", ["tenant_id"])
    op.create_index("ix_membership_exit_requests_member_id", "membership_exit_requests", ["member_id"])
    op.create_index(
        "uq_exit_request_one_pending_per_member",
        "membership_exit_requests",
        ["tenant_id", "member_id"],
        unique=True,
        sqlite_where=sa.text("status = 'pending'"),
        postgresql_where=sa.text("status = 'pending'"),
    )


def downgrade() -> None:
    op.drop_index("uq_exit_request_one_pending_per_member", table_name="membership_exit_requests")
    op.drop_index("ix_membership_exit_requests_member_id", table_name="membership_exit_requests")
    op.drop_index("ix_membership_exit_requests_tenant_id", table_name="membership_exit_requests")
    op.drop_index("ix_exit_request_tenant_status", table_name="membership_exit_requests")
    op.drop_table("membership_exit_requests")
