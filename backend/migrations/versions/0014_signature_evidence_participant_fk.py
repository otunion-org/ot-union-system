"""Bind signature evidence to a real participant of its request.

Revision ID: 0014_signature_evidence_participant_fk
Revises: 0013_signature_integrity_checks
"""
from alembic import op

revision = "0014_signature_evidence_participant_fk"
down_revision = "0013_signature_integrity_checks"
branch_labels = None
depends_on = None


def upgrade() -> None:
    with op.batch_alter_table("signature_evidence") as batch_op:
        batch_op.create_foreign_key(
            "fk_signature_evidence_participant",
            "signature_participants",
            ["tenant_id", "request_id", "participant_subject"],
            ["tenant_id", "request_id", "subject"],
        )


def downgrade() -> None:
    with op.batch_alter_table("signature_evidence") as batch_op:
        batch_op.drop_constraint("fk_signature_evidence_participant", type_="foreignkey")
