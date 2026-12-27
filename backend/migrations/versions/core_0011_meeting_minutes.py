"""Add versioned meeting minutes."""
from alembic import op
import sqlalchemy as sa
revision = "core_0011_meeting_minutes"
down_revision = "core_0010_meeting_attendance"
branch_labels = None
depends_on = None

def upgrade() -> None:
    op.create_table("meeting_minutes",
        sa.Column("id", sa.Uuid(), nullable=False), sa.Column("tenant_id", sa.Uuid(), nullable=False),
        sa.Column("meeting_id", sa.Uuid(), nullable=False), sa.Column("version_number", sa.Integer(), nullable=False),
        sa.Column("chairperson", sa.String(180), nullable=False), sa.Column("secretary", sa.String(180), nullable=False),
        sa.Column("summary", sa.String(5000), nullable=False), sa.Column("discussion", sa.String(10000), nullable=False),
        sa.Column("voting_record", sa.String(5000), nullable=True), sa.Column("resolutions", sa.String(10000), nullable=False),
        sa.Column("attachments_note", sa.String(2000), nullable=True), sa.Column("status", sa.String(20), nullable=False, server_default="draft"),
        sa.Column("change_note", sa.String(500), nullable=False), sa.Column("created_by", sa.String(255), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["tenant_id"], ["tenants.id"]),
        sa.ForeignKeyConstraint(["tenant_id","meeting_id"], ["meetings.tenant_id","meetings.id"], name="fk_meeting_minutes_tenant_meeting"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("tenant_id","meeting_id","version_number", name="uq_meeting_minutes_version"))
    op.create_index("ix_meeting_minutes_tenant_id","meeting_minutes",["tenant_id"])
    op.create_index("ix_meeting_minutes_meeting_id","meeting_minutes",["meeting_id"])
    op.create_index("ix_meeting_minutes_tenant_meeting","meeting_minutes",["tenant_id","meeting_id","version_number"])

def downgrade() -> None:
    op.drop_index("ix_meeting_minutes_tenant_meeting",table_name="meeting_minutes")
    op.drop_index("ix_meeting_minutes_meeting_id",table_name="meeting_minutes")
    op.drop_index("ix_meeting_minutes_tenant_id",table_name="meeting_minutes")
    op.drop_table("meeting_minutes")
