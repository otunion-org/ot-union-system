"""Add append-only membership status history.

Revision ID: 0014_member_status_history
Revises: 0013_legacy_workspace_records
"""
from alembic import op
import sqlalchemy as sa

revision = "core_0014_member_status_history"
down_revision = "core_0013_legacy_workspace_records"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "member_status_history",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("tenant_id", sa.Uuid(), nullable=False),
        sa.Column("member_id", sa.Uuid(), nullable=False),
        sa.Column("previous_status", sa.String(24), nullable=True),
        sa.Column("new_status", sa.String(24), nullable=False),
        sa.Column("changed_by", sa.String(255), nullable=False),
        sa.Column("note", sa.String(1000), nullable=True),
        sa.Column("changed_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["tenant_id"], ["tenants.id"]),
        sa.ForeignKeyConstraint(["member_id"], ["members.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_member_status_history_tenant_id", "member_status_history", ["tenant_id"])
    op.create_index("ix_member_status_history_member_id", "member_status_history", ["member_id"])
    op.create_index(
        "ix_member_status_history_tenant_member_time",
        "member_status_history",
        ["tenant_id", "member_id", "changed_at"],
    )


def downgrade() -> None:
    op.drop_index("ix_member_status_history_tenant_member_time", table_name="member_status_history")
    op.drop_index("ix_member_status_history_member_id", table_name="member_status_history")
    op.drop_index("ix_member_status_history_tenant_id", table_name="member_status_history")
    op.drop_table("member_status_history")
