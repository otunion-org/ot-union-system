"""Link reply documents to their parent document within the same tenant.

Revision ID: 0006_document_reply_link
Revises: 0005_governance_tasks
"""
from alembic import op
import sqlalchemy as sa

revision = "0006_document_reply_link"
down_revision = "0005_governance_tasks"
branch_labels = None
depends_on = None


def upgrade() -> None:
    with op.batch_alter_table("documents") as batch_op:
        batch_op.add_column(
            sa.Column("reply_to_document_id", sa.Uuid(), nullable=True)
        )
        batch_op.create_unique_constraint(
            "uq_document_tenant_id", ["tenant_id", "id"]
        )
        batch_op.create_foreign_key(
            "fk_document_reply_same_tenant",
            "documents",
            ["tenant_id", "reply_to_document_id"],
            ["tenant_id", "id"],
        )


def downgrade() -> None:
    with op.batch_alter_table("documents") as batch_op:
        batch_op.drop_constraint(
            "fk_document_reply_same_tenant", type_="foreignkey"
        )
        batch_op.drop_column("reply_to_document_id")
        batch_op.drop_constraint(
            "uq_document_tenant_id", type_="unique"
        )
