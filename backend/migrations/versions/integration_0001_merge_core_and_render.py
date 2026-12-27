"""Join the preserved Render migration history with the unified core module history.

This merge revision deliberately keeps the existing feature branch revisions
0003_legal_records and 0004_innovation_records intact, while applying the
document/meeting/task/collective-agreement schema chain copied from main.
"""
from alembic import op

revision = "integration_0001_merge_core_and_render"
down_revision = ("0004_innovation_records", "core_0014_member_status_history")
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Schema changes are applied by the two parent migration branches.
    pass


def downgrade() -> None:
    # Downgrading this merge point does not reverse either parent branch.
    pass
