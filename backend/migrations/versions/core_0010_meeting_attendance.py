"""Add tenant-scoped meeting attendance register."""
from alembic import op
import sqlalchemy as sa

revision = "core_0010_meeting_attendance"
down_revision = "core_0009_task_completion_reports"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "meeting_attendance",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("tenant_id", sa.Uuid(), nullable=False),
        sa.Column("meeting_id", sa.Uuid(), nullable=False),
        sa.Column("attendee_subject", sa.String(length=255), nullable=False),
        sa.Column("display_name", sa.String(length=180), nullable=False),
        sa.Column("responsible_unit", sa.String(length=160), nullable=True),
        sa.Column("status", sa.String(length=24), nullable=False, server_default="present"),
        sa.Column("note", sa.String(length=500), nullable=True),
        sa.Column("recorded_by", sa.String(length=255), nullable=False),
        sa.Column("recorded_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["tenant_id"], ["tenants.id"]),
        sa.ForeignKeyConstraint(
            ["tenant_id", "meeting_id"], ["meetings.tenant_id", "meetings.id"],
            name="fk_meeting_attendance_tenant_meeting",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("tenant_id", "meeting_id", "attendee_subject",
                            name="uq_meeting_attendance_person"),
    )
    op.create_index("ix_meeting_attendance_tenant_id", "meeting_attendance", ["tenant_id"])
    op.create_index("ix_meeting_attendance_meeting_id", "meeting_attendance", ["meeting_id"])
    op.create_index(
        "ix_meeting_attendance_tenant_meeting_status", "meeting_attendance",
        ["tenant_id", "meeting_id", "status"],
    )


def downgrade() -> None:
    op.drop_index("ix_meeting_attendance_tenant_meeting_status", table_name="meeting_attendance")
    op.drop_index("ix_meeting_attendance_meeting_id", table_name="meeting_attendance")
    op.drop_index("ix_meeting_attendance_tenant_id", table_name="meeting_attendance")
    op.drop_table("meeting_attendance")
