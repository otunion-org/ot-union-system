"""Add tenant-scoped document assignment workflow.

Revision ID: 0004_document_assignments
"""
from alembic import op
import sqlalchemy as sa

revision = "core_0004_document_assignments"
down_revision = "core_0003_document_register"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "document_assignments",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("tenant_id", sa.Uuid(), nullable=False),
        sa.Column("document_id", sa.Uuid(), nullable=False),
        sa.Column("assignee_subject", sa.String(length=255), nullable=False),
        sa.Column("assigned_by", sa.String(length=255), nullable=False),
        sa.Column("responsible_unit", sa.String(length=160), nullable=True),
        sa.Column("due_date", sa.Date(), nullable=True),
        sa.Column("note", sa.String(length=1000), nullable=True),
        sa.Column("status", sa.String(length=24), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["tenant_id"], ["tenants.id"]),
        sa.ForeignKeyConstraint(
            ["tenant_id", "document_id"],
            ["document_records.tenant_id", "document_records.id"],
            name="fk_document_assignment_tenant_document",
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_document_assignments_tenant_id",
        "document_assignments",
        ["tenant_id"],
    )
    op.create_index(
        "ix_document_assignment_tenant_status",
        "document_assignments",
        ["tenant_id", "status"],
    )
    op.create_index(
        "ix_document_assignment_document_created",
        "document_assignments",
        ["document_id", "created_at"],
    )
    op.create_index(
        "ix_document_assignments_document_id",
        "document_assignments",
        ["document_id"],
    )


def downgrade() -> None:
    op.drop_index("ix_document_assignments_document_id", table_name="document_assignments")
    op.drop_index("ix_document_assignment_document_created", table_name="document_assignments")
    op.drop_index("ix_document_assignment_tenant_status", table_name="document_assignments")
    op.drop_index("ix_document_assignments_tenant_id", table_name="document_assignments")
    op.drop_table("document_assignments")
