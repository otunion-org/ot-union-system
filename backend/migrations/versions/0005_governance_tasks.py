"""Add governance action tasks linked to decisions.

Revision ID: 0005_governance_tasks
Revises: 0003_documents
"""
from alembic import op
import sqlalchemy as sa

revision = "0005_governance_tasks"
down_revision = "0003_documents"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "governance_tasks",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("tenant_id", sa.Uuid(), nullable=False),
        sa.Column("decision_id", sa.Uuid(), nullable=False),
        sa.Column("task_number", sa.String(length=60), nullable=False),
        sa.Column("title", sa.String(length=240), nullable=False),
        sa.Column("description", sa.String(length=2000), nullable=True),
        sa.Column("assigned_to_subject", sa.String(length=255), nullable=False),
        sa.Column("start_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("due_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("progress_percent", sa.Integer(), nullable=False),
        sa.Column("status", sa.String(length=24), nullable=False),
        sa.Column("completion_note", sa.String(length=2000), nullable=True),
        sa.Column("evidence_ref", sa.String(length=255), nullable=True),
        sa.Column("reviewed_by_subject", sa.String(length=255), nullable=True),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_by_subject", sa.String(length=255), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["tenant_id"], ["tenants.id"]),
        sa.ForeignKeyConstraint(
            ["tenant_id", "decision_id"],
            ["governance_decisions.tenant_id", "governance_decisions.id"],
            name="fk_governance_task_decision_tenant",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("tenant_id", "task_number", name="uq_governance_task_number"),
    )
    op.create_index("ix_governance_tasks_tenant_id", "governance_tasks", ["tenant_id"])
    op.create_index("ix_governance_tasks_decision_id", "governance_tasks", ["decision_id"])
    op.create_index("ix_governance_task_tenant_status_due", "governance_tasks", ["tenant_id", "status", "due_at"])
    op.create_index("ix_governance_task_tenant_decision", "governance_tasks", ["tenant_id", "decision_id"])


def downgrade() -> None:
    op.drop_index("ix_governance_task_tenant_decision", table_name="governance_tasks")
    op.drop_index("ix_governance_task_tenant_status_due", table_name="governance_tasks")
    op.drop_index("ix_governance_tasks_decision_id", table_name="governance_tasks")
    op.drop_index("ix_governance_tasks_tenant_id", table_name="governance_tasks")
    op.drop_table("governance_tasks")
