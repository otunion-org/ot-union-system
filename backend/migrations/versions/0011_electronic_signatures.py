"""Create electronic signature request and evidence foundation.

Revision ID: 0011_electronic_signatures
Revises: 0010_active_role_grant_unique
"""
from alembic import op
import sqlalchemy as sa

revision = "0011_electronic_signatures"
down_revision = "0010_active_role_grant_unique"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Ensure the referenced composite key exists before creating the FK.
    bind = op.get_bind()
    unique_keys = {
        tuple(item["column_names"])
        for item in sa.inspect(bind).get_unique_constraints("document_versions")
    }
    if ("tenant_id", "id") not in unique_keys:
        with op.batch_alter_table("document_versions") as batch_op:
            batch_op.create_unique_constraint(
                "uq_document_version_tenant_id", ["tenant_id", "id"]
            )
    op.create_table(
        "signature_requests",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("tenant_id", sa.Uuid(), nullable=False),
        sa.Column("document_id", sa.Uuid(), nullable=False),
        sa.Column("document_version_id", sa.Uuid(), nullable=False),
        sa.Column("document_sha256", sa.String(64), nullable=False),
        sa.Column("status", sa.String(24), nullable=False),
        sa.Column("created_by_subject", sa.String(255), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("cancelled_at", sa.DateTime(timezone=True), nullable=True),
        sa.CheckConstraint("status IN ('pending', 'partially_signed', 'signed', 'declined', 'cancelled', 'expired')", name="ck_signature_request_status"),
        sa.CheckConstraint("length(document_sha256) = 64", name="ck_signature_request_hash_length"),
        sa.ForeignKeyConstraint(["tenant_id"], ["tenants.id"]),
        sa.ForeignKeyConstraint(["tenant_id", "document_id"], ["documents.tenant_id", "documents.id"], name="fk_signature_request_document_tenant"),
        sa.ForeignKeyConstraint(["tenant_id", "document_version_id"], ["document_versions.tenant_id", "document_versions.id"], name="fk_signature_request_version_tenant"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("tenant_id", "id", name="uq_signature_request_tenant_id"),
    )
    op.create_index("ix_signature_requests_tenant_id", "signature_requests", ["tenant_id"])
    op.create_index("ix_signature_request_tenant_status", "signature_requests", ["tenant_id", "status", "created_at"])
    op.create_table(
        "signature_participants",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("tenant_id", sa.Uuid(), nullable=False),
        sa.Column("request_id", sa.Uuid(), nullable=False),
        sa.Column("subject", sa.String(255), nullable=False),
        sa.Column("sequence_number", sa.Integer(), nullable=False),
        sa.Column("status", sa.String(24), nullable=False),
        sa.Column("declined_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("status IN ('pending', 'declined', 'signed')", name="ck_signature_participant_status"),
        sa.ForeignKeyConstraint(["tenant_id"], ["tenants.id"]),
        sa.ForeignKeyConstraint(["tenant_id", "request_id"], ["signature_requests.tenant_id", "signature_requests.id"], name="fk_signature_participant_request_tenant"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("tenant_id", "request_id", "subject", name="uq_signature_participant_subject"),
    )
    op.create_index("ix_signature_participants_tenant_id", "signature_participants", ["tenant_id"])
    op.create_index("ix_signature_participant_subject", "signature_participants", ["tenant_id", "subject", "status"])
    op.create_table(
        "signature_evidence",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("tenant_id", sa.Uuid(), nullable=False),
        sa.Column("request_id", sa.Uuid(), nullable=False),
        sa.Column("participant_subject", sa.String(255), nullable=False),
        sa.Column("provider", sa.String(80), nullable=False),
        sa.Column("provider_evidence_id", sa.String(255), nullable=False),
        sa.Column("document_sha256", sa.String(64), nullable=False),
        sa.Column("certificate_subject", sa.String(500), nullable=True),
        sa.Column("certificate_serial", sa.String(255), nullable=True),
        sa.Column("signed_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("verified_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["tenant_id"], ["tenants.id"]),
        sa.ForeignKeyConstraint(["tenant_id", "request_id"], ["signature_requests.tenant_id", "signature_requests.id"], name="fk_signature_evidence_request_tenant"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("tenant_id", "provider", "provider_evidence_id", name="uq_signature_provider_evidence"),
    )
    op.create_index("ix_signature_evidence_tenant_id", "signature_evidence", ["tenant_id"])
    op.create_index("ix_signature_evidence_request", "signature_evidence", ["tenant_id", "request_id"])


def downgrade() -> None:
    op.drop_index("ix_signature_evidence_request", table_name="signature_evidence")
    op.drop_index("ix_signature_evidence_tenant_id", table_name="signature_evidence")
    op.drop_table("signature_evidence")
    op.drop_index("ix_signature_participant_subject", table_name="signature_participants")
    op.drop_index("ix_signature_participants_tenant_id", table_name="signature_participants")
    op.drop_table("signature_participants")
    op.drop_index("ix_signature_request_tenant_status", table_name="signature_requests")
    op.drop_index("ix_signature_requests_tenant_id", table_name="signature_requests")
    op.drop_table("signature_requests")
