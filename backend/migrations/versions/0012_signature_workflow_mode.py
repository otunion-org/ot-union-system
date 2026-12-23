"""Add sequential/parallel workflow mode to signature requests.

Revision ID: 0012_signature_workflow_mode
Revises: 0011_electronic_signatures
"""
from alembic import op
import sqlalchemy as sa

revision = "0012_signature_workflow_mode"
down_revision = "0011_electronic_signatures"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Batch mode supports SQLite test databases and PostgreSQL deployments.
    with op.batch_alter_table("signature_requests") as batch_op:
        batch_op.add_column(
            sa.Column("workflow_mode", sa.String(16), nullable=False, server_default="sequential")
        )
        batch_op.create_check_constraint(
            "ck_signature_request_workflow_mode",
            "workflow_mode IN ('sequential', 'parallel')",
        )


def downgrade() -> None:
    with op.batch_alter_table("signature_requests") as batch_op:
        batch_op.drop_constraint("ck_signature_request_workflow_mode", type_="check")
        batch_op.drop_column("workflow_mode")
