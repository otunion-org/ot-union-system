"""Compatibility placeholder for the legacy workspace migration.

The Render migration branch already creates legal_records and innovation_records
in revisions 0003_legal_records and 0004_innovation_records. Recreating those
tables here would fail on fresh databases after both migration branches run.
"""
from alembic import op  # noqa: F401

revision = "core_0013_legacy_workspace_records"
down_revision = "core_0012_collective_agreement"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # These tables are created by the preserved Render migration branch.
    pass


def downgrade() -> None:
    # The preserved Render branch owns these tables and their downgrade.
    pass
