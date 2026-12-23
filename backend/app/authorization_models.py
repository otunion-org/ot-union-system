import uuid
from datetime import datetime, timezone

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class Permission(Base):
    """Global permission vocabulary; assigning it to a role is tenant-specific."""

    __tablename__ = "permissions"
    __table_args__ = (
        UniqueConstraint("code", name="uq_permission_code"),
        CheckConstraint("length(code) > 2", name="ck_permission_code_nonempty"),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    code: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str] = mapped_column(String(300), nullable=False)
    module: Mapped[str] = mapped_column(String(60), nullable=False)
    sensitivity: Mapped[str] = mapped_column(String(20), default="internal", nullable=False)
    is_active: Mapped[bool] = mapped_column(default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)


class RolePermission(Base):
    """Explicit tenant-approved mapping from a role to one permission."""

    __tablename__ = "role_permissions"
    __table_args__ = (
        ForeignKeyConstraint(["tenant_id"], ["tenants.id"], name="fk_role_permission_tenant"),
        ForeignKeyConstraint(["permission_id"], ["permissions.id"], name="fk_role_permission_permission"),
        UniqueConstraint("tenant_id", "role", "permission_id", name="uq_tenant_role_permission"),
        CheckConstraint("length(role) > 1", name="ck_role_permission_role_nonempty"),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[uuid.UUID] = mapped_column(nullable=False, index=True)
    role: Mapped[str] = mapped_column(String(60), nullable=False)
    permission_id: Mapped[uuid.UUID] = mapped_column(nullable=False, index=True)
    granted_by_subject: Mapped[str] = mapped_column(String(255), nullable=False)
    authority_ref: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)
