"""Add integrity constraints to signature participants and evidence.

Revision ID: 0013_signature_integrity_checks
Revises: 0012_signature_workflow_mode
"""
from alembic import op

revision = "0013_signature_integrity_checks"
down_revision = "0012_signature_workflow_mode"
branch_labels = None
depends_on = None


def upgrade() -> None:
    with op.batch_alter_table("signature_participants") as batch_op:
        batch_op.create_check_constraint(
            "ck_signature_participant_sequence_positive",
            "sequence_number >= 1",
        )
    with op.batch_alter_table("signature_evidence") as batch_op:
        batch_op.create_check_constraint(
            "ck_signature_evidence_hash_length",
            "length(document_sha256) = 64",
        )


def downgrade() -> None:
    with op.batch_alter_table("signature_evidence") as batch_op:
        batch_op.drop_constraint("ck_signature_evidence_hash_length", type_="check")
    with op.batch_alter_table("signature_participants") as batch_op:
        batch_op.drop_constraint("ck_signature_participant_sequence_positive", type_="check")
