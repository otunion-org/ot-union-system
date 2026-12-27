"""Add concurrency-safe document number sequences.

Revision ID: 0006_document_number_sequences
"""
from alembic import op
import sqlalchemy as sa

revision = "core_0006_document_number_sequences"
down_revision = "core_0005_document_metadata"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "document_number_sequences",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("tenant_id", sa.Uuid(), nullable=False),
        sa.Column("document_year", sa.Integer(), nullable=False),
        sa.Column("series_code", sa.String(length=8), nullable=False),
        sa.Column("last_value", sa.Integer(), nullable=False, server_default="0"),
        sa.ForeignKeyConstraint(["tenant_id"], ["tenants.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "tenant_id", "document_year", "series_code",
            name="uq_document_sequence_scope",
        ),
    )


def downgrade() -> None:
    op.drop_table("document_number_sequences")
