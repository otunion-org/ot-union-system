"""Add tenant-scoped unique key required by signature version foreign keys.

Revision ID: 0026_document_version_tenant_key
Revises: 0025_document_taxonomy_sequences
"""
from alembic import op
import sqlalchemy as sa

revision = "0026_document_version_tenant_key"
down_revision = "0025_document_taxonomy_sequences"
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    existing = {
        tuple(item["column_names"])
        for item in sa.inspect(bind).get_unique_constraints("document_versions")
    }
    if ("tenant_id", "id") not in existing:
        with op.batch_alter_table("document_versions") as batch_op:
            batch_op.create_unique_constraint(
                "uq_document_version_tenant_id",
                ["tenant_id", "id"],
            )


def downgrade() -> None:
    bind = op.get_bind()
    # The signature migration (0011) adds a composite FK against this key.
    # Since Alembic downgrades newer revisions first, remove that dependent FK
    # here; 0011's subsequent downgrade drops signature_requests itself.
    if sa.inspect(bind).has_table("signature_requests"):
        foreign_keys = {
            item["name"]
            for item in sa.inspect(bind).get_foreign_keys("signature_requests")
        }
        if "fk_signature_request_version_tenant" in foreign_keys:
            with op.batch_alter_table("signature_requests") as batch_op:
                batch_op.drop_constraint(
                    "fk_signature_request_version_tenant", type_="foreignkey"
                )

    existing = {
        item["name"]
        for item in sa.inspect(bind).get_unique_constraints("document_versions")
    }
    if "uq_document_version_tenant_id" in existing:
        with op.batch_alter_table("document_versions") as batch_op:
            batch_op.drop_constraint("uq_document_version_tenant_id", type_="unique")
