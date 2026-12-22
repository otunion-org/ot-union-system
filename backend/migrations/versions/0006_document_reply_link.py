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
    op.create_unique_constraint(
        "uq_document_tenant_id", "documents", ["tenant_id", "id"]
    )
    op.add_column(
        "documents",
        sa.Column("reply_to_document_id", sa.Uuid(), nullable=True),
    )
    op.create_foreign_key(
        "fk_document_reply_same_tenant",
        "documents",
        "documents",
        ["tenant_id", "reply_to_document_id"],
        ["tenant_id", "id"],
    )


def downgrade() -> None:
    op.drop_constraint("fk_document_reply_same_tenant", "documents", type_="foreignkey")
    op.drop_column("documents", "reply_to_document_id")
    op.drop_constraint("uq_document_tenant_id", "documents", type_="unique")
