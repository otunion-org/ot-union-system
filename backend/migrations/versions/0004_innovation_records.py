"""Add tenant-scoped records for the twelve innovation modules."""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0004_innovation_records"
down_revision = "0003_legal_records"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "innovation_records",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("tenant_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("tenants.id"), nullable=False),
        sa.Column("module_key", sa.String(length=40), nullable=False),
        sa.Column("title", sa.String(length=240), nullable=False),
        sa.Column("status", sa.String(length=40), nullable=False, server_default="new"),
        sa.Column("due_date", sa.DateTime(timezone=True), nullable=True),
        sa.Column("payload", sa.JSON(), nullable=False),
        sa.Column("created_by", sa.String(length=255), nullable=False),
        sa.Column("updated_by", sa.String(length=255), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_innovation_records_tenant_id", "innovation_records", ["tenant_id"])
    op.create_index("ix_innovation_tenant_module_created", "innovation_records", ["tenant_id", "module_key", "created_at"])
    op.create_index("ix_innovation_tenant_status", "innovation_records", ["tenant_id", "status"])


def downgrade() -> None:
    op.drop_index("ix_innovation_tenant_status", table_name="innovation_records")
    op.drop_index("ix_innovation_tenant_module_created", table_name="innovation_records")
    op.drop_index("ix_innovation_records_tenant_id", table_name="innovation_records")
    op.drop_table("innovation_records")
