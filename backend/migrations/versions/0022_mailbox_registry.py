"""Add tenant-scoped mailbox registry, sync cursors and mail provenance.

Revision ID: 0021_mailbox_registry
Revises: 0020_database_role_permissions
"""
from alembic import op
import sqlalchemy as sa

revision = "0021_mailbox_registry"
down_revision = "0020_database_role_permissions"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "mailbox_connections",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("tenant_id", sa.Uuid(), nullable=False),
        sa.Column("provider", sa.String(24), server_default="gmail", nullable=False),
        sa.Column("email_address", sa.String(254), nullable=False),
        sa.Column("display_label", sa.String(120), nullable=False),
        sa.Column("status", sa.String(32), server_default="pending_authorization", nullable=False),
        sa.Column("token_secret_ref", sa.String(512), nullable=True),
        sa.Column("authorized_by_subject", sa.String(255), nullable=True),
        sa.Column("connected_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("revoked_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("provider = 'gmail'", name="ck_mailbox_provider"),
        sa.CheckConstraint("status IN ('pending_authorization', 'connected', 'paused', 'revoked', 'error')", name="ck_mailbox_status"),
        sa.ForeignKeyConstraint(["tenant_id"], ["tenants.id"], name="fk_mailbox_connections_tenant"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("tenant_id", "id", name="uq_mailbox_tenant_id"),
        sa.UniqueConstraint("tenant_id", "provider", "email_address", name="uq_mailbox_tenant_provider_email"),
    )
    op.create_index("ix_mailbox_connections_tenant_id", "mailbox_connections", ["tenant_id"])
    op.create_index("ix_mailbox_tenant_status", "mailbox_connections", ["tenant_id", "status"])

    op.create_table(
        "mailbox_sync_states",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("tenant_id", sa.Uuid(), nullable=False),
        sa.Column("mailbox_id", sa.Uuid(), nullable=False),
        sa.Column("sync_mode", sa.String(24), nullable=False),
        sa.Column("provider_cursor", sa.String(1000), nullable=True),
        sa.Column("is_complete", sa.Boolean(), server_default=sa.false(), nullable=False),
        sa.Column("last_success_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("last_error_code", sa.String(80), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("sync_mode IN ('historical_import', 'incremental')", name="ck_mailbox_sync_mode"),
        sa.ForeignKeyConstraint(["tenant_id"], ["tenants.id"], name="fk_mailbox_sync_states_tenant"),
        sa.ForeignKeyConstraint(["tenant_id", "mailbox_id"], ["mailbox_connections.tenant_id", "mailbox_connections.id"], name="fk_mailbox_sync_tenant"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("tenant_id", "mailbox_id", "sync_mode", name="uq_mailbox_sync_mode"),
    )
    op.create_index("ix_mailbox_sync_states_tenant_id", "mailbox_sync_states", ["tenant_id"])
    op.create_index("ix_mailbox_sync_states_mailbox_id", "mailbox_sync_states", ["mailbox_id"])
    op.create_index("ix_mailbox_sync_tenant_mailbox", "mailbox_sync_states", ["tenant_id", "mailbox_id"])

    op.create_table(
        "imported_mail_messages",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("tenant_id", sa.Uuid(), nullable=False),
        sa.Column("mailbox_id", sa.Uuid(), nullable=False),
        sa.Column("provider_message_id", sa.String(512), nullable=False),
        sa.Column("provider_thread_id", sa.String(512), nullable=True),
        sa.Column("received_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("content_sha256", sa.String(64), nullable=True),
        sa.Column("review_status", sa.String(24), server_default="pending_review", nullable=False),
        sa.Column("document_id", sa.Uuid(), nullable=True),
        sa.Column("imported_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("review_status IN ('pending_review', 'approved', 'rejected')", name="ck_imported_mail_review_status"),
        sa.ForeignKeyConstraint(["tenant_id"], ["tenants.id"], name="fk_imported_mail_messages_tenant"),
        sa.ForeignKeyConstraint(["tenant_id", "mailbox_id"], ["mailbox_connections.tenant_id", "mailbox_connections.id"], name="fk_imported_mail_mailbox_tenant"),
        sa.ForeignKeyConstraint(["tenant_id", "document_id"], ["documents.tenant_id", "documents.id"], name="fk_imported_mail_document_tenant"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("tenant_id", "mailbox_id", "provider_message_id", name="uq_imported_mail_provider_message"),
    )
    op.create_index("ix_imported_mail_messages_tenant_id", "imported_mail_messages", ["tenant_id"])
    op.create_index("ix_imported_mail_messages_mailbox_id", "imported_mail_messages", ["mailbox_id"])
    op.create_index("ix_imported_mail_review_queue", "imported_mail_messages", ["tenant_id", "review_status", "received_at"])


def downgrade() -> None:
    op.drop_index("ix_imported_mail_review_queue", table_name="imported_mail_messages")
    op.drop_index("ix_imported_mail_messages_mailbox_id", table_name="imported_mail_messages")
    op.drop_index("ix_imported_mail_messages_tenant_id", table_name="imported_mail_messages")
    op.drop_table("imported_mail_messages")
    op.drop_index("ix_mailbox_sync_tenant_mailbox", table_name="mailbox_sync_states")
    op.drop_index("ix_mailbox_sync_states_mailbox_id", table_name="mailbox_sync_states")
    op.drop_index("ix_mailbox_sync_states_tenant_id", table_name="mailbox_sync_states")
    op.drop_table("mailbox_sync_states")
    op.drop_index("ix_mailbox_tenant_status", table_name="mailbox_connections")
    op.drop_index("ix_mailbox_connections_tenant_id", table_name="mailbox_connections")
    op.drop_table("mailbox_connections")
