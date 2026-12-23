"""Add optional expiry to electronic signature requests.

Revision ID: 0015_signature_request_expiry
Revises: 0014_signature_evidence_participant_fk
"""
from alembic import op
import sqlalchemy as sa

revision = "0015_signature_request_expiry"
down_revision = "0014_signature_evidence_participant_fk"
branch_labels = None
depends_on = None


def upgrade() -> None:
    with op.batch_alter_table("signature_requests") as batch_op:
        batch_op.add_column(sa.Column("expires_at", sa.DateTime(timezone=True), nullable=True))


def downgrade() -> None:
    with op.batch_alter_table("signature_requests") as batch_op:
        batch_op.drop_column("expires_at")
