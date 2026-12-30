"""Add tenant-scoped tasks linked to meeting decisions.

Revision ID: 0008_tasks
"""
from alembic import op
import sqlalchemy as sa

revision = "core_0008_tasks"
down_revision = "core_0007_meetings_and_decisions"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_index(
        "uq_meeting_decision_tenant_id_id", "meeting_decisions", ["tenant_id", "id"], unique=True
    )
    op.create_table(
        "tasks",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("tenant_id", sa.Uuid(), nullable=False),
        sa.Column("decision_id", sa.Uuid(), nullable=True),
        sa.Column("title", sa.String(length=240), nullable=False),
        sa.Column("description", sa.String(length=3000), nullable=True),
        sa.Column("owner_subject", sa.String(length=255), nullable=False),
        sa.Column("responsible_unit", sa.String(length=160), nullable=True),
        sa.Column("due_date", sa.Date(), nullable=True),
        sa.Column("status", sa.String(length=24), nullable=False, server_default="open"),
        sa.Column("created_by", sa.String(length=255), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["tenant_id"], ["tenants.id"]),
        sa.ForeignKeyConstraint(
            ["tenant_id", "decision_id"],
            ["meeting_decisions.tenant_id", "meeting_decisions.id"],
            name="fk_task_tenant_decision",
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_tasks_tenant_id", "tasks", ["tenant_id"])
    op.create_index("ix_tasks_decision_id", "tasks", ["decision_id"])
    op.create_index("ix_task_tenant_status_due", "tasks", ["tenant_id", "status", "due_date"])
    op.create_index("ix_task_tenant_owner", "tasks", ["tenant_id", "owner_subject"])


def downgrade() -> None:
    op.drop_index("ix_task_tenant_owner", table_name="tasks")
    op.drop_index("ix_task_tenant_status_due", table_name="tasks")
    op.drop_index("ix_tasks_decision_id", table_name="tasks")
    op.drop_index("ix_tasks_tenant_id", table_name="tasks")
    op.drop_table("tasks")
    op.drop_index("uq_meeting_decision_tenant_id_id", table_name="meeting_decisions")
