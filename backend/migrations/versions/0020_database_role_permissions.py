"""Create explicit tenant-scoped role-to-permission mappings.

Revision ID: 0020_database_role_permissions
Revises: 0019_safety_incidents
"""
from alembic import op
import sqlalchemy as sa

revision = "0020_database_role_permissions"
down_revision = "0019_safety_incidents"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "permissions",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("code", sa.String(length=100), nullable=False),
        sa.Column("description", sa.String(length=300), nullable=False),
        sa.Column("module", sa.String(length=60), nullable=False),
        sa.Column("sensitivity", sa.String(length=20), server_default="internal", nullable=False),
        sa.Column("is_active", sa.Boolean(), server_default=sa.true(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("length(code) > 2", name="ck_permission_code_nonempty"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("code", name="uq_permission_code"),
    )
    op.create_table(
        "role_permissions",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("tenant_id", sa.Uuid(), nullable=False),
        sa.Column("role", sa.String(length=60), nullable=False),
        sa.Column("permission_id", sa.Uuid(), nullable=False),
        sa.Column("granted_by_subject", sa.String(length=255), nullable=False),
        sa.Column("authority_ref", sa.String(length=255), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("length(role) > 1", name="ck_role_permission_role_nonempty"),
        sa.ForeignKeyConstraint(["tenant_id"], ["tenants.id"], name="fk_role_permission_tenant"),
        sa.ForeignKeyConstraint(["permission_id"], ["permissions.id"], name="fk_role_permission_permission"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("tenant_id", "role", "permission_id", name="uq_tenant_role_permission"),
    )
    op.create_index("ix_role_permissions_tenant_id", "role_permissions", ["tenant_id"])
    op.create_index("ix_role_permissions_permission_id", "role_permissions", ["permission_id"])


def downgrade() -> None:
    op.drop_index("ix_role_permissions_permission_id", table_name="role_permissions")
    op.drop_index("ix_role_permissions_tenant_id", table_name="role_permissions")
    op.drop_table("role_permissions")
    op.drop_table("permissions")
