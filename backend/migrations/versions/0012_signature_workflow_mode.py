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
    op.add_column(
        "signature_requests",
        sa.Column("workflow_mode", sa.String(16), nullable=False, server_default="sequential"),
    )
    op.create_check_constraint(
        "ck_signature_request_workflow_mode",
        "signature_requests",
        "workflow_mode IN ('sequential', 'parallel')",
    )


def downgrade() -> None:
    op.drop_constraint(
        "ck_signature_request_workflow_mode",
        "signature_requests",
        type_="check",
    )
    op.drop_column("signature_requests", "workflow_mode")
