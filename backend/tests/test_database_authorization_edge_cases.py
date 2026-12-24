import uuid
from datetime import datetime, timedelta, timezone

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.authorization import has_effective_permission
from app.authorization_models import Permission, RolePermission
from app.database import Base
from app.models import RoleAssignment, Tenant, UserAccount
from app.security import Principal
from app import authorization


def make_db():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    return Session(engine)


def add_identity(db, monkeypatch, *, subject="rbac-user"):
    tenant = Tenant(name="RBAC Test", slug=f"rbac-{uuid.uuid4().hex[:10]}", is_active=True)
    db.add(tenant)
    db.flush()
    account = UserAccount(
        tenant_id=tenant.id,
        issuer="https://identity.example",
        subject=subject,
        is_active=True,
    )
    db.add(account)
    db.flush()
    monkeypatch.setattr(authorization.settings, "oidc_issuer", "https://identity.example")
    principal = Principal(
        subject=subject,
        tenant_id=str(tenant.id),
        scopes=frozenset({"documents:read"}),
    )
    return tenant, account, principal


def add_permission(db, *, active=True):
    permission = Permission(
        code="documents:read",
        description="Read documents",
        module="documents",
        sensitivity="internal",
        is_active=active,
    )
    db.add(permission)
    db.flush()
    return permission


def test_role_permission_mapping_from_another_tenant_never_grants_access(monkeypatch):
    db = make_db()
    try:
        tenant_a, account_a, principal_a = add_identity(db, monkeypatch, subject="user-a")
        tenant_b = Tenant(name="Other tenant", slug=f"other-{uuid.uuid4().hex[:10]}", is_active=True)
        db.add(tenant_b)
        db.flush()
        permission = add_permission(db)
        db.add(RoleAssignment(
            tenant_id=tenant_a.id,
            user_id=account_a.id,
            role="document_reader",
            valid_from=datetime.now(timezone.utc) - timedelta(minutes=1),
        ))
        db.add(RolePermission(
            tenant_id=tenant_b.id,
            role="document_reader",
            permission_id=permission.id,
            granted_by_subject="authorized-body",
            authority_ref="DECISION-RBAC-TEST",
        ))
        db.flush()

        assert has_effective_permission(db, principal_a, "documents:read") is False
    finally:
        db.close()


def test_inactive_permission_is_not_effective(monkeypatch):
    db = make_db()
    try:
        tenant, account, principal = add_identity(db, monkeypatch)
        permission = add_permission(db, active=False)
        db.add(RoleAssignment(
            tenant_id=tenant.id,
            user_id=account.id,
            role="document_reader",
            valid_from=datetime.now(timezone.utc) - timedelta(minutes=1),
        ))
        db.add(RolePermission(
            tenant_id=tenant.id,
            role="document_reader",
            permission_id=permission.id,
            granted_by_subject="authorized-body",
            authority_ref="DECISION-RBAC-TEST",
        ))
        db.flush()

        assert has_effective_permission(db, principal, "documents:read") is False
    finally:
        db.close()


def test_future_role_assignment_does_not_grant_access_early(monkeypatch):
    db = make_db()
    try:
        tenant, account, principal = add_identity(db, monkeypatch)
        permission = add_permission(db)
        db.add(RoleAssignment(
            tenant_id=tenant.id,
            user_id=account.id,
            role="document_reader",
            valid_from=datetime.now(timezone.utc) + timedelta(days=1),
        ))
        db.add(RolePermission(
            tenant_id=tenant.id,
            role="document_reader",
            permission_id=permission.id,
            granted_by_subject="authorized-body",
            authority_ref="DECISION-RBAC-TEST",
        ))
        db.flush()

        assert has_effective_permission(db, principal, "documents:read") is False
    finally:
        db.close()


def test_malformed_principal_tenant_id_denies_without_database_lookup():
    db = make_db()
    try:
        principal = Principal(
            subject="user-a",
            tenant_id="not-a-uuid",
            scopes=frozenset({"documents:read"}),
        )
        assert has_effective_permission(db, principal, "documents:read") is False
    finally:
        db.close()
