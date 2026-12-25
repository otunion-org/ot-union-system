"""Seed mailbox permission vocabulary without granting any role access.

Revision ID: 0023_mailbox_permission_vocabulary
Revises: 0023_mailbox_oauth_state
"""
from datetime import datetime, timezone
import uuid

from alembic import op
import sqlalchemy as sa

revision = "0023_mailbox_permission_vocabulary"
down_revision = "0023_mailbox_oauth_state"
branch_labels = None
depends_on = None

PERMISSIONS = (
    {
        "id": uuid.UUID("b2b8f11a-1d3f-4c5a-8e91-000000000001"),
        "code": "mailboxes:read",
        "description": "View registered organizational mailboxes and connection status",
        "module": "mailboxes",
        "sensitivity": "restricted",
        "is_active": True,
        "created_at": datetime(2026, 12, 24, tzinfo=timezone.utc),
    },
    {
        "id": uuid.UUID("b2b8f11a-1d3f-4c5a-8e91-000000000002"),
        "code": "mailboxes:connect",
        "description": "Start or revoke owner-authorized mailbox OAuth connections",
        "module": "mailboxes",
        "sensitivity": "restricted",
        "is_active": True,
        "created_at": datetime(2026, 12, 24, tzinfo=timezone.utc),
    },
    {
        "id": uuid.UUID("b2b8f11a-1d3f-4c5a-8e91-000000000003"),
        "code": "mailboxes:sync",
        "description": "Start and inspect approved mailbox synchronization jobs",
        "module": "mailboxes",
        "sensitivity": "restricted",
        "is_active": True,
        "created_at": datetime(2026, 12, 24, tzinfo=timezone.utc),
    },
)


def upgrade() -> None:
    permissions = sa.table(
        "permissions",
        sa.column("id", sa.Uuid()),
        sa.column("code", sa.String(100)),
        sa.column("description", sa.String(300)),
        sa.column("module", sa.String(60)),
        sa.column("sensitivity", sa.String(20)),
        sa.column("is_active", sa.Boolean()),
        sa.column("created_at", sa.DateTime(timezone=True)),
    )
    op.bulk_insert(permissions, list(PERMISSIONS))


def downgrade() -> None:
    op.execute(
        sa.text(
            "DELETE FROM permissions WHERE code IN "
            "('mailboxes:read', 'mailboxes:connect', 'mailboxes:sync')"
        )
    )
