"""Add document classification metadata and explicit ACL grant records.

Revision ID: 0008_document_metadata_acl
Revises: 0007_document_versions
"""
from alembic import op
import sqlalchemy as sa

revision = "0008_document_metadata_acl"
down_revision = "0007_document_versions"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "documents",
        sa.Column("document_type", sa.String(length=40), server_default="general", nullable=False),
    )
    op.add_column(
        "documents",
        sa.Column("classification", sa.String(length=24), server_default="internal", nullable=False),
    )
    with op.batch_alter_table("documents") as batch_op:
        batch_op.create_check_constraint(
            "ck_document_classification",
            "classification IN ('public', 'internal', 'confidential', 'restricted')",
        )
        batch_op.create_check_constraint(
            "ck_document_type",
            "document_type IN ('general', 'correspondence', 'minutes', 'resolution', 'contract', 'dispute', 'evidence', 'other')",
        )
    op.create_table(
        "document_permissions",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("tenant_id", sa.Uuid(), nullable=False),
        sa.Column("document_id", sa.Uuid(), nullable=False),
        sa.Column("subject", sa.String(length=255), nullable=False),
        sa.Column("permission", sa.String(length=24), nullable=False),
        sa.Column("granted_by_subject", sa.String(length=255), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("revoked_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint(
            "permission IN ('read', 'write', 'approve', 'download')",
            name="ck_document_permission_value",
        ),
        sa.ForeignKeyConstraint(["tenant_id"], ["tenants.id"]),
        sa.ForeignKeyConstraint(
            ["tenant_id", "document_id"],
            ["documents.tenant_id", "documents.id"],
            name="fk_document_permission_document_tenant",
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_document_permission_subject",
        "document_permissions",
        ["tenant_id", "document_id", "subject"],
    )
    op.create_index(
        "ix_document_permission_expiry",
        "document_permissions",
        ["tenant_id", "expires_at"],
    )


def downgrade() -> None:
    op.drop_index("ix_document_permission_expiry", table_name="document_permissions")
    op.drop_index("ix_document_permission_subject", table_name="document_permissions")
    op.drop_table("document_permissions")
    with op.batch_alter_table("documents") as batch_op:
        batch_op.drop_constraint("ck_document_type", type_="check")
        batch_op.drop_constraint("ck_document_classification", type_="check")
        batch_op.drop_column("classification")
        batch_op.drop_column("document_type")
