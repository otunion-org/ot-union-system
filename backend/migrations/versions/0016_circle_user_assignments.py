"""Add time-bounded user-to-circle assignments.

Revision ID: 0016_circle_user_assignments
Revises: 0015_signature_request_expiry
"""
from alembic import op
import sqlalchemy as sa

revision = "0016_circle_user_assignments"
down_revision = "0015_signature_request_expiry"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "circle_user_assignments",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("tenant_id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("circle_id", sa.Uuid(), nullable=False),
        sa.Column("assigned_by_subject", sa.String(length=255), nullable=False),
        sa.Column("authority_ref", sa.String(length=255), nullable=False),
        sa.Column("valid_from", sa.DateTime(timezone=True), nullable=False),
        sa.Column("valid_until", sa.DateTime(timezone=True), nullable=True),
        sa.Column("revoked_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("revoked_by_subject", sa.String(length=255), nullable=True),
        sa.Column("revocation_reason", sa.String(length=500), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint(
            "valid_until IS NULL OR valid_until > valid_from",
            name="ck_circle_assignment_validity_order",
        ),
        sa.CheckConstraint(
            "(revoked_at IS NULL AND revoked_by_subject IS NULL AND revocation_reason IS NULL) OR "
            "(revoked_at IS NOT NULL AND revoked_by_subject IS NOT NULL AND revocation_reason IS NOT NULL)",
            name="ck_circle_assignment_revocation_complete",
        ),
        sa.ForeignKeyConstraint(
            ["tenant_id", "user_id"],
            ["user_accounts.tenant_id", "user_accounts.id"],
            name="fk_circle_assignment_user_tenant",
        ),
        sa.ForeignKeyConstraint(
            ["tenant_id", "circle_id"],
            ["circles.tenant_id", "circles.id"],
            name="fk_circle_assignment_circle_tenant",
        ),
        sa.ForeignKeyConstraint(["tenant_id"], ["tenants.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_circle_user_assignments_tenant_id", "circle_user_assignments", ["tenant_id"])
    op.create_index("ix_circle_user_assignments_user_id", "circle_user_assignments", ["user_id"])
    op.create_index("ix_circle_user_assignments_circle_id", "circle_user_assignments", ["circle_id"])
    op.create_index("ix_circle_assignment_tenant_user_active", "circle_user_assignments", ["tenant_id", "user_id", "revoked_at"])
    op.create_index("ix_circle_assignment_tenant_circle_active", "circle_user_assignments", ["tenant_id", "circle_id", "revoked_at"])


def downgrade() -> None:
    op.drop_index("ix_circle_assignment_tenant_circle_active", table_name="circle_user_assignments")
    op.drop_index("ix_circle_assignment_tenant_user_active", table_name="circle_user_assignments")
    op.drop_index("ix_circle_user_assignments_circle_id", table_name="circle_user_assignments")
    op.drop_index("ix_circle_user_assignments_user_id", table_name="circle_user_assignments")
    op.drop_index("ix_circle_user_assignments_tenant_id", table_name="circle_user_assignments")
    op.drop_table("circle_user_assignments")
