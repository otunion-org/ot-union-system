"""Add tenant-scoped unique key required by signature version foreign keys.

Revision ID: 0026_document_version_tenant_key
Revises: 0025_document_taxonomy_sequences
"""
from alembic import op

revision = "0026_document_version_tenant_key"
down_revision = "0025_document_taxonomy_sequences"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_unique_constraint(
        "uq_document_version_tenant_id",
        "document_versions",
        ["tenant_id", "id"],
    )


def downgrade() -> None:
    op.drop_constraint(
        "uq_document_version_tenant_id",
        "document_versions",
        type_="unique",
    )
