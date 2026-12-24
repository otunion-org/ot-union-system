"""Add tenant-scoped document register.

Revision ID: 0003_document_register
"""
from alembic import op
import sqlalchemy as sa

revision = "0003_document_register"
down_revision = "0002_audit_events"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "document_records",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("tenant_id", sa.Uuid(), nullable=False),
        sa.Column("document_number", sa.String(length=40), nullable=False),
        sa.Column("document_type", sa.String(length=40), nullable=False),
        sa.Column("title", sa.String(length=180), nullable=False),
        sa.Column("counterparty", sa.String(length=180), nullable=True),
        sa.Column("document_date", sa.Date(), nullable=False),
        sa.Column("responsible_unit", sa.String(length=120), nullable=True),
        sa.Column("due_date", sa.Date(), nullable=True),
        sa.Column("summary", sa.Text(), nullable=True),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("created_by", sa.String(length=255), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["tenant_id"], ["tenants.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("tenant_id", "document_number", name="uq_document_tenant_number"),
    )
    op.create_index("ix_document_records_tenant_id", "document_records", ["tenant_id"])
    op.create_index("ix_document_tenant_created", "document_records", ["tenant_id", "created_at"])
    op.create_index("ix_document_tenant_status", "document_records", ["tenant_id", "status"])
    op.create_table(
        "document_assignments",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("tenant_id", sa.Uuid(), nullable=False),
        sa.Column("document_id", sa.Uuid(), nullable=False),
        sa.Column("assignee_subject", sa.String(length=255), nullable=False),
        sa.Column("assigned_by", sa.String(length=255), nullable=False),
        sa.Column("responsible_unit", sa.String(length=120), nullable=True),
        sa.Column("due_date", sa.Date(), nullable=True),
        sa.Column("note", sa.Text(), nullable=True),
        sa.Column("status", sa.String(length=24), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["tenant_id"], ["tenants.id"]),
        sa.ForeignKeyConstraint(["document_id"], ["document_records.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_document_assignments_tenant_id", "document_assignments", ["tenant_id"])
    op.create_index("ix_document_assignments_document_id", "document_assignments", ["document_id"])
    op.create_index("ix_document_assignment_tenant_document", "document_assignments", ["tenant_id", "document_id"])
    op.create_index("ix_document_assignment_tenant_assignee", "document_assignments", ["tenant_id", "assignee_subject"])
    op.create_table(
        "document_versions",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("tenant_id", sa.Uuid(), nullable=False),
        sa.Column("document_id", sa.Uuid(), nullable=False),
        sa.Column("version_number", sa.Integer(), nullable=False),
        sa.Column("title", sa.String(length=180), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("summary", sa.Text(), nullable=True),
        sa.Column("changed_by", sa.String(length=255), nullable=False),
        sa.Column("change_note", sa.String(length=500), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["tenant_id"], ["tenants.id"]),
        sa.ForeignKeyConstraint(["document_id"], ["document_records.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("tenant_id", "document_id", "version_number", name="uq_document_version_number"),
    )
    op.create_index("ix_document_versions_tenant_id", "document_versions", ["tenant_id"])
    op.create_index("ix_document_versions_document_id", "document_versions", ["document_id"])
    op.create_index("ix_document_versions_tenant_document", "document_versions", ["tenant_id", "document_id"])
    op.create_table(
        "document_attachments",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("tenant_id", sa.Uuid(), nullable=False),
        sa.Column("document_id", sa.Uuid(), nullable=False),
        sa.Column("storage_key", sa.String(length=80), nullable=False),
        sa.Column("original_filename", sa.String(length=180), nullable=False),
        sa.Column("media_type", sa.String(length=80), nullable=False),
        sa.Column("byte_size", sa.Integer(), nullable=False),
        sa.Column("sha256", sa.String(length=64), nullable=False),
        sa.Column("uploaded_by", sa.String(length=255), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["tenant_id"], ["tenants.id"]),
        sa.ForeignKeyConstraint(["document_id"], ["document_records.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("tenant_id", "storage_key", name="uq_attachment_tenant_storage_key"),
    )
    op.create_index("ix_document_attachments_tenant_id", "document_attachments", ["tenant_id"])
    op.create_index("ix_document_attachments_document_id", "document_attachments", ["document_id"])
    op.create_index("ix_attachment_tenant_document", "document_attachments", ["tenant_id", "document_id"])


def downgrade() -> None:
    op.drop_index("ix_attachment_tenant_document", table_name="document_attachments")
    op.drop_index("ix_document_attachments_document_id", table_name="document_attachments")
    op.drop_index("ix_document_attachments_tenant_id", table_name="document_attachments")
    op.drop_table("document_attachments")
    op.drop_index("ix_document_versions_tenant_document", table_name="document_versions")
    op.drop_index("ix_document_versions_document_id", table_name="document_versions")
    op.drop_index("ix_document_versions_tenant_id", table_name="document_versions")
    op.drop_table("document_versions")
    op.drop_index("ix_document_assignment_tenant_assignee", table_name="document_assignments")
    op.drop_index("ix_document_assignment_tenant_document", table_name="document_assignments")
    op.drop_index("ix_document_assignments_document_id", table_name="document_assignments")
    op.drop_index("ix_document_assignments_tenant_id", table_name="document_assignments")
    op.drop_table("document_assignments")
    op.drop_index("ix_document_tenant_status", table_name="document_records")
    op.drop_index("ix_document_tenant_created", table_name="document_records")
    op.drop_index("ix_document_records_tenant_id", table_name="document_records")
    op.drop_table("document_records")
