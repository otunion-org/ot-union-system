"""Add tenant-scoped, auditable safety incident records.

Revision ID: 0019_safety_incidents
Revises: 0018_membership_exit_requests
"""
from alembic import op
import sqlalchemy as sa

revision = "0019_safety_incidents"
down_revision = "0018_membership_exit_requests"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "safety_incidents",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("tenant_id", sa.Uuid(), nullable=False),
        sa.Column("occurred_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("location", sa.String(length=180), nullable=False),
        sa.Column("category", sa.String(length=40), nullable=False),
        sa.Column("severity", sa.String(length=16), nullable=False),
        sa.Column("description", sa.String(length=2000), nullable=False),
        sa.Column("secure_evidence_ref", sa.String(length=255), nullable=True),
        sa.Column("confidentiality", sa.String(length=16), server_default="standard", nullable=False),
        sa.Column("status", sa.String(length=24), server_default="received", nullable=False),
        sa.Column("reported_by_subject", sa.String(length=255), nullable=False),
        sa.Column("reviewed_by_subject", sa.String(length=255), nullable=True),
        sa.Column("reviewed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("category IN ('slip_trip_fall', 'vehicle', 'equipment', 'ergonomics', 'chemical', 'environment', 'near_miss', 'other')", name="ck_safety_incident_category"),
        sa.CheckConstraint("severity IN ('low', 'medium', 'high', 'critical')", name="ck_safety_incident_severity"),
        sa.CheckConstraint("confidentiality IN ('standard', 'restricted')", name="ck_safety_incident_confidentiality"),
        sa.CheckConstraint("status IN ('received', 'triage', 'action_pending', 'resolved', 'closed')", name="ck_safety_incident_status"),
        sa.ForeignKeyConstraint(["tenant_id"], ["tenants.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_safety_incident_tenant_time", "safety_incidents", ["tenant_id", "occurred_at"])
    op.create_index("ix_safety_incident_tenant_status", "safety_incidents", ["tenant_id", "status"])


def downgrade() -> None:
    op.drop_index("ix_safety_incident_tenant_status", table_name="safety_incidents")
    op.drop_index("ix_safety_incident_tenant_time", table_name="safety_incidents")
    op.drop_table("safety_incidents")
