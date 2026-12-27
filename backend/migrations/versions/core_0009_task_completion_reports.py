"""Add task completion report submissions and review."""
from alembic import op
import sqlalchemy as sa

revision = "core_0009_task_completion_reports"
down_revision = "core_0008_tasks"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_index("uq_task_tenant_id_id", "tasks", ["tenant_id", "id"], unique=True)
    op.create_table(
        "task_completion_reports",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("tenant_id", sa.Uuid(), nullable=False),
        sa.Column("task_id", sa.Uuid(), nullable=False),
        sa.Column("report_text", sa.String(length=5000), nullable=False),
        sa.Column("outcome", sa.String(length=24), nullable=False, server_default="submitted"),
        sa.Column("submitted_by", sa.String(length=255), nullable=False),
        sa.Column("submitted_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("reviewer_subject", sa.String(length=255), nullable=True),
        sa.Column("review_note", sa.String(length=2000), nullable=True),
        sa.Column("reviewed_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["tenant_id"], ["tenants.id"]),
        sa.ForeignKeyConstraint(
            ["tenant_id", "task_id"], ["tasks.tenant_id", "tasks.id"],
            name="fk_task_report_tenant_task",
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_task_completion_reports_tenant_id", "task_completion_reports", ["tenant_id"])
    op.create_index("ix_task_completion_reports_task_id", "task_completion_reports", ["task_id"])
    op.create_index(
        "ix_task_report_tenant_task_submitted", "task_completion_reports",
        ["tenant_id", "task_id", "submitted_at"],
    )


def downgrade() -> None:
    op.drop_index("ix_task_report_tenant_task_submitted", table_name="task_completion_reports")
    op.drop_index("ix_task_completion_reports_task_id", table_name="task_completion_reports")
    op.drop_index("ix_task_completion_reports_tenant_id", table_name="task_completion_reports")
    op.drop_table("task_completion_reports")
    op.drop_index("uq_task_tenant_id_id", table_name="tasks")
