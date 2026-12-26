"""Create tenant-scoped legal case register and append-only timeline."""
from alembic import op
import sqlalchemy as sa

revision = "0013_legal_case_register"
down_revision = "0012_collective_agreement"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "legal_cases",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("tenant_id", sa.Uuid(), nullable=False),
        sa.Column("member_id", sa.Uuid(), nullable=True),
        sa.Column("case_number", sa.String(60), nullable=False),
        sa.Column("category", sa.String(40), nullable=False),
        sa.Column("title", sa.String(240), nullable=False),
        sa.Column("summary", sa.String(4000), nullable=False),
        sa.Column("status", sa.String(24), server_default="open", nullable=False),
        sa.Column("confidentiality", sa.String(20), server_default="restricted", nullable=False),
        sa.Column("assigned_to", sa.String(255), nullable=True),
        sa.Column("opened_by", sa.String(255), nullable=False),
        sa.Column("opened_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("closed_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["tenant_id"], ["tenants.id"]),
        sa.ForeignKeyConstraint(["tenant_id", "member_id"], ["members.tenant_id", "members.id"], name="fk_legal_case_member"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("tenant_id", "case_number", name="uq_legal_case_tenant_number"),
        sa.UniqueConstraint("tenant_id", "id", name="uq_legal_case_tenant_id"),
    )
    op.create_index("ix_legal_cases_tenant_id", "legal_cases", ["tenant_id"])
    op.create_index("ix_legal_cases_member_id", "legal_cases", ["member_id"])
    op.create_index("ix_legal_case_tenant_status", "legal_cases", ["tenant_id", "status"])
    op.create_table(
        "legal_case_events",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("tenant_id", sa.Uuid(), nullable=False),
        sa.Column("case_id", sa.Uuid(), nullable=False),
        sa.Column("event_type", sa.String(32), nullable=False),
        sa.Column("note", sa.String(3000), nullable=False),
        sa.Column("created_by", sa.String(255), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["tenant_id"], ["tenants.id"]),
        sa.ForeignKeyConstraint(["tenant_id", "case_id"], ["legal_cases.tenant_id", "legal_cases.id"], name="fk_legal_event_case"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_legal_case_events_tenant_id", "legal_case_events", ["tenant_id"])
    op.create_index("ix_legal_case_events_case_id", "legal_case_events", ["case_id"])
    op.create_index("ix_legal_case_events_tenant_case_date", "legal_case_events", ["tenant_id", "case_id", "created_at"])


def downgrade() -> None:
    op.drop_index("ix_legal_case_events_tenant_case_date", table_name="legal_case_events")
    op.drop_index("ix_legal_case_events_case_id", table_name="legal_case_events")
    op.drop_index("ix_legal_case_events_tenant_id", table_name="legal_case_events")
    op.drop_table("legal_case_events")
    op.drop_index("ix_legal_case_tenant_status", table_name="legal_cases")
    op.drop_index("ix_legal_cases_member_id", table_name="legal_cases")
    op.drop_index("ix_legal_cases_tenant_id", table_name="legal_cases")
    op.drop_table("legal_cases")
