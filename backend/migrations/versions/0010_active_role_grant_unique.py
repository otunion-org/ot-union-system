"""Allow historical role grants and enforce one active grant per role.

Revision ID: 0010_active_role_grant_unique
Revises: 0009_role_assignment_lifecycle
"""
from alembic import op
import sqlalchemy as sa

revision = "0010_active_role_grant_unique"
down_revision = "0009_role_assignment_lifecycle"
branch_labels = None
depends_on = None


def upgrade() -> None:
    with op.batch_alter_table("role_assignments") as batch_op:
        batch_op.drop_constraint("uq_user_tenant_role", type_="unique")
    op.create_index(
        "uq_active_tenant_user_role",
        "role_assignments",
        ["tenant_id", "user_id", "role"],
        unique=True,
        sqlite_where=sa.text("revoked_at IS NULL"),
        postgresql_where=sa.text("revoked_at IS NULL"),
    )


def downgrade() -> None:
    op.drop_index("uq_active_tenant_user_role", table_name="role_assignments")
    with op.batch_alter_table("role_assignments") as batch_op:
        batch_op.create_unique_constraint(
            "uq_user_tenant_role",
            ["tenant_id", "user_id", "role"],
        )
