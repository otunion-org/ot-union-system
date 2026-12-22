"""Add provenance and lifecycle metadata to role assignments.

Revision ID: 0009_role_assignment_lifecycle
Revises: 0008_document_metadata_acl
"""
from alembic import op
import sqlalchemy as sa

revision = "0009_role_assignment_lifecycle"
down_revision = "0008_document_metadata_acl"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("role_assignments", sa.Column("granted_by_subject", sa.String(length=255), nullable=True))
    op.add_column("role_assignments", sa.Column("authority_ref", sa.String(length=255), nullable=True))
    op.add_column("role_assignments", sa.Column("valid_from", sa.DateTime(timezone=True), nullable=True))
    op.add_column("role_assignments", sa.Column("valid_until", sa.DateTime(timezone=True), nullable=True))
    op.add_column("role_assignments", sa.Column("revoked_at", sa.DateTime(timezone=True), nullable=True))
    op.add_column("role_assignments", sa.Column("revoked_by_subject", sa.String(length=255), nullable=True))
    op.add_column("role_assignments", sa.Column("revocation_reason", sa.String(length=500), nullable=True))
    op.execute(sa.text("UPDATE role_assignments SET valid_from = created_at WHERE valid_from IS NULL"))

    # SQLite requires batch table recreation for NOT NULL and CHECK changes.
    with op.batch_alter_table("role_assignments") as batch_op:
        batch_op.alter_column(
            "valid_from",
            existing_type=sa.DateTime(timezone=True),
            nullable=False,
        )
        batch_op.create_check_constraint(
            "ck_role_assignment_validity_order",
            "valid_until IS NULL OR valid_until > valid_from",
        )
        batch_op.create_check_constraint(
            "ck_role_assignment_revocation_complete",
            "(revoked_at IS NULL AND revoked_by_subject IS NULL AND revocation_reason IS NULL) OR "
            "(revoked_at IS NOT NULL AND revoked_by_subject IS NOT NULL AND revocation_reason IS NOT NULL)",
        )
    op.create_index(
        "ix_role_assignment_tenant_user_active",
        "role_assignments",
        ["tenant_id", "user_id", "revoked_at"],
    )


def downgrade() -> None:
    op.drop_index("ix_role_assignment_tenant_user_active", table_name="role_assignments")
    with op.batch_alter_table("role_assignments") as batch_op:
        batch_op.drop_constraint("ck_role_assignment_revocation_complete", type_="check")
        batch_op.drop_constraint("ck_role_assignment_validity_order", type_="check")
        for column in (
            "revocation_reason",
            "revoked_by_subject",
            "revoked_at",
            "valid_until",
            "valid_from",
            "authority_ref",
            "granted_by_subject",
        ):
            batch_op.drop_column(column)
