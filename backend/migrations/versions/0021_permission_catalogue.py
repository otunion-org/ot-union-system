"""Seed the permission vocabulary without granting any role access.

Revision ID: 0021_permission_catalogue
Revises: 0020_database_role_permissions
"""
import uuid

from alembic import op
import sqlalchemy as sa

revision = "0021_permission_catalogue"
down_revision = "0020_database_role_permissions"
branch_labels = None
depends_on = None

PERMISSIONS = (
    ("documents:read", "Read ordinary union documents", "documents", "internal"),
    ("documents:create", "Create draft documents", "documents", "internal"),
    ("documents:update", "Update draft documents", "documents", "internal"),
    ("documents:approve", "Approve documents under an approved delegation", "documents", "confidential"),
    ("documents:restricted_read", "Read restricted documents", "documents", "restricted"),
    ("members:read", "Read minimum necessary member directory fields", "members", "confidential"),
    ("members:manage", "Manage membership-linked records", "members", "confidential"),
    ("members:restricted_read", "Read restricted member personal information", "members", "restricted"),
    ("circles:read", "Read circle structure and assignments", "circles", "internal"),
    ("circles:manage", "Manage circle structure under approved authority", "circles", "confidential"),
    ("governance:read", "Read governance meetings and decisions", "governance", "confidential"),
    ("governance:create", "Prepare governance meeting records", "governance", "confidential"),
    ("governance:approve", "Approve governance records under approved authority", "governance", "restricted"),
    ("tasks:read", "Read assigned tasks", "tasks", "internal"),
    ("tasks:manage", "Create and update tasks", "tasks", "internal"),
    ("disputes:read", "Read non-restricted dispute metadata", "disputes", "confidential"),
    ("disputes:manage", "Manage dispute workflow metadata", "disputes", "confidential"),
    ("disputes:evidence_read", "Read restricted dispute evidence", "disputes", "restricted"),
    ("agreement:read", "Read collective agreement monitoring records", "agreement", "internal"),
    ("agreement:update", "Update agreement implementation evidence", "agreement", "confidential"),
    ("agreement:verify", "Verify agreement clause implementation", "agreement", "restricted"),
    ("safety:read", "Read non-restricted safety incident metadata", "safety", "confidential"),
    ("safety:create", "Create safety incident reports", "safety", "confidential"),
    ("safety:restricted_read", "Read restricted safety incident records", "safety", "restricted"),
    ("finance:read", "Read authorized finance summaries", "finance", "confidential"),
    ("finance:manage", "Manage finance records", "finance", "restricted"),
    ("finance:approve", "Approve finance transactions under approved authority", "finance", "restricted"),
    ("communications:read", "Read internal communications content", "communications", "internal"),
    ("communications:publish", "Publish official union communications", "communications", "confidential"),
    ("surveys:manage", "Create and manage member surveys", "surveys", "internal"),
    ("audit:read", "Read security audit metadata", "audit", "restricted"),
    ("audit:export", "Export security audit records", "audit", "restricted"),
)

permission_table = sa.table(
    "permissions",
    sa.column("id", sa.Uuid()),
    sa.column("code", sa.String(100)),
    sa.column("description", sa.String(300)),
    sa.column("module", sa.String(60)),
    sa.column("sensitivity", sa.String(20)),
    sa.column("is_active", sa.Boolean()),
    sa.column("created_at", sa.DateTime(timezone=True)),
)


def upgrade() -> None:
    from datetime import datetime, timezone

    rows = [
        {
            "id": uuid.uuid5(uuid.NAMESPACE_URL, f"otunion.permission.{code}"),
            "code": code,
            "description": description,
            "module": module,
            "sensitivity": sensitivity,
            "is_active": True,
            "created_at": datetime.now(timezone.utc),
        }
        for code, description, module, sensitivity in PERMISSIONS
    ]
    op.bulk_insert(permission_table, rows)


def downgrade() -> None:
    codes = [code for code, _description, _module, _sensitivity in PERMISSIONS]
    connection = op.get_bind()
    for code in codes:
        connection.execute(
            sa.text("DELETE FROM permissions WHERE code = :code"),
            {"code": code},
        )
