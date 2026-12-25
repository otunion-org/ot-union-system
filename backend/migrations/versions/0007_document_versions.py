"""Add immutable metadata for document file versions.

Revision ID: 0007_document_versions
Revises: 0006_document_reply_link
"""
from alembic import op
import sqlalchemy as sa

revision = "0007_document_versions"
down_revision = "0006_document_reply_link"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "document_versions",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("tenant_id", sa.Uuid(), nullable=False),
        sa.Column("document_id", sa.Uuid(), nullable=False),
        sa.Column("version_number", sa.Integer(), nullable=False),
        sa.Column("storage_key", sa.String(length=512), nullable=False),
        sa.Column("original_filename", sa.String(length=255), nullable=False),
        sa.Column("content_type", sa.String(length=127), nullable=False),
        sa.Column("byte_size", sa.Integer(), nullable=False),
        sa.Column("sha256", sa.String(length=64), nullable=False),
        sa.Column("uploaded_by_subject", sa.String(length=255), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("version_number >= 1", name="ck_document_version_positive_number"),
        sa.CheckConstraint("byte_size > 0", name="ck_document_version_positive_size"),
        sa.CheckConstraint("length(sha256) = 64", name="ck_document_version_sha256_length"),
        sa.ForeignKeyConstraint(["tenant_id"], ["tenants.id"]),
        sa.ForeignKeyConstraint(
            ["tenant_id", "document_id"],
            ["documents.tenant_id", "documents.id"],
            name="fk_document_version_document_tenant",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("tenant_id", "document_id", "version_number", name="uq_document_version_number"),
        sa.UniqueConstraint("tenant_id", "id", name="uq_document_version_tenant_id"),
        sa.UniqueConstraint("storage_key", name="uq_document_version_storage_key"),
    )
    op.create_index(
        "ix_document_versions_tenant_document",
        "document_versions",
        ["tenant_id", "document_id"],
    )


def downgrade() -> None:
    op.drop_index("ix_document_versions_tenant_document", table_name="document_versions")
    op.drop_table("document_versions")
