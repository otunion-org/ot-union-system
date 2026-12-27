"""Expand official correspondence metadata fields.

Revision ID: 0005_document_metadata
"""
from alembic import op
import sqlalchemy as sa

revision = "core_0005_document_metadata"
down_revision = "core_0004_document_assignments"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("document_records", sa.Column("category_code", sa.String(length=8), server_default="COR", nullable=False))
    op.add_column("document_records", sa.Column("counterparty", sa.String(length=180), nullable=True))
    op.add_column("document_records", sa.Column("document_date", sa.Date(), nullable=True))
    op.add_column("document_records", sa.Column("received_at", sa.DateTime(timezone=True), nullable=True))
    op.add_column("document_records", sa.Column("sent_at", sa.DateTime(timezone=True), nullable=True))
    op.add_column("document_records", sa.Column("responsible_unit", sa.String(length=160), nullable=True))
    op.add_column("document_records", sa.Column("due_date", sa.Date(), nullable=True))
    op.add_column("document_records", sa.Column("summary", sa.String(length=2000), nullable=True))
    op.create_index(
        "ix_document_tenant_category_status",
        "document_records",
        ["tenant_id", "category_code", "status"],
    )


def downgrade() -> None:
    op.drop_index("ix_document_tenant_category_status", table_name="document_records")
    op.drop_column("document_records", "summary")
    op.drop_column("document_records", "due_date")
    op.drop_column("document_records", "responsible_unit")
    op.drop_column("document_records", "sent_at")
    op.drop_column("document_records", "received_at")
    op.drop_column("document_records", "document_date")
    op.drop_column("document_records", "counterparty")
    op.drop_column("document_records", "category_code")
