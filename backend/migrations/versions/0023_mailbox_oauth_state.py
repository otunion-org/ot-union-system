"""Add single-use, tenant-bound Gmail OAuth transaction records.

Revision ID: 0023_mailbox_oauth_state
Revises: 0022_mailbox_registry
"""
from alembic import op
import sqlalchemy as sa

revision = "0023_mailbox_oauth_state"
down_revision = "0022_mailbox_registry"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "mailbox_oauth_states",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("tenant_id", sa.Uuid(), nullable=False),
        sa.Column("mailbox_id", sa.Uuid(), nullable=False),
        sa.Column("actor_subject", sa.String(255), nullable=False),
        sa.Column("state_hash", sa.String(64), nullable=False),
        sa.Column("nonce_hash", sa.String(64), nullable=False),
        sa.Column("pkce_verifier_secret_ref", sa.String(512), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("consumed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("length(state_hash) >= 64", name="ck_mailbox_oauth_state_hash"),
        sa.ForeignKeyConstraint(["tenant_id"], ["tenants.id"], name="fk_mailbox_oauth_states_tenant"),
        sa.ForeignKeyConstraint(["tenant_id", "mailbox_id"], ["mailbox_connections.tenant_id", "mailbox_connections.id"], name="fk_mailbox_oauth_state_mailbox_tenant"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("state_hash", name="uq_mailbox_oauth_state_hash"),
    )
    op.create_index("ix_mailbox_oauth_states_tenant_id", "mailbox_oauth_states", ["tenant_id"])
    op.create_index("ix_mailbox_oauth_states_mailbox_id", "mailbox_oauth_states", ["mailbox_id"])
    op.create_index("ix_mailbox_oauth_state_expiry", "mailbox_oauth_states", ["expires_at", "consumed_at"])


def downgrade() -> None:
    op.drop_index("ix_mailbox_oauth_state_expiry", table_name="mailbox_oauth_states")
    op.drop_index("ix_mailbox_oauth_states_mailbox_id", table_name="mailbox_oauth_states")
    op.drop_index("ix_mailbox_oauth_states_tenant_id", table_name="mailbox_oauth_states")
    op.drop_table("mailbox_oauth_states")
