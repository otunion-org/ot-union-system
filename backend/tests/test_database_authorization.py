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


def seed_identity(db, monkeypatch):
    tenant = Tenant(name="Test Union", slug=f"test-{uuid.uuid4().hex[:8]}", is_active=True)
    db.add(tenant)
    db.flush()
    account = UserAccount(
        tenant_id=tenant.id,
        issuer="https://identity.example",
        subject="user-123",
        is_active=True,
    )
    db.add(account)
    db.flush()
    monkeypatch.setattr(authorization.settings, "oidc_issuer", "https://identity.example")
    principal = Principal(
        subject="user-123",
        tenant_id=str(tenant.id),
        scopes=frozenset({"documents:read"}),
    )
    return tenant, account, principal


def test_permission_requires_active_database_role_mapping(monkeypatch):
    db = make_db()
    try:
        tenant, account, principal = seed_identity(db, monkeypatch)
        permission = Permission(
            code="documents:read",
            description="Read ordinary documents",
            module="documents",
            sensitivity="internal",
            is_active=True,
        )
        db.add(permission)
        db.flush()
        db.add(RoleAssignment(
            tenant_id=tenant.id,
            user_id=account.id,
            role="document_officer",
            valid_from=datetime.now(timezone.utc) - timedelta(minutes=1),
        ))
        db.flush()
        assert has_effective_permission(db, principal, "documents:read") is False

        db.add(RolePermission(
            tenant_id=tenant.id,
            role="document_officer",
            permission_id=permission.id,
            granted_by_subject="governing-body",
            authority_ref="DECISION-TEST-001",
        ))
        db.flush()
        assert has_effective_permission(db, principal, "documents:read") is True
    finally:
        db.close()


def test_token_scope_alone_never_grants_permission(monkeypatch):
    db = make_db()
    try:
        tenant, account, principal = seed_identity(db, monkeypatch)
        assert has_effective_permission(db, principal, "documents:read") is False
    finally:
        db.close()


def test_expired_or_revoked_role_grant_denies_permission(monkeypatch):
    db = make_db()
    try:
        tenant, account, principal = seed_identity(db, monkeypatch)
        permission = Permission(
            code="documents:read",
            description="Read ordinary documents",
            module="documents",
            is_active=True,
        )
        db.add(permission)
        db.flush()
        db.add(RolePermission(
            tenant_id=tenant.id,
            role="document_officer",
            permission_id=permission.id,
            granted_by_subject="governing-body",
            authority_ref="DECISION-TEST-002",
        ))
        db.add(RoleAssignment(
            tenant_id=tenant.id,
            user_id=account.id,
            role="document_officer",
            valid_from=datetime.now(timezone.utc) - timedelta(days=2),
            valid_until=datetime.now(timezone.utc) - timedelta(days=1),
        ))
        db.flush()
        assert has_effective_permission(db, principal, "documents:read") is False
    finally:
        db.close()


def test_missing_token_scope_denies_even_with_database_grant(monkeypatch):
    db = make_db()
    try:
        tenant, account, principal = seed_identity(db, monkeypatch)
        permission = Permission(
            code="documents:read",
            description="Read ordinary documents",
            module="documents",
            is_active=True,
        )
        db.add(permission)
        db.flush()
        db.add(RolePermission(
            tenant_id=tenant.id,
            role="document_officer",
            permission_id=permission.id,
            granted_by_subject="governing-body",
            authority_ref="DECISION-TEST-003",
        ))
        db.add(RoleAssignment(
            tenant_id=tenant.id,
            user_id=account.id,
            role="document_officer",
            valid_from=datetime.now(timezone.utc) - timedelta(minutes=1),
        ))
        db.flush()
        no_scope = Principal(principal.subject, principal.tenant_id, frozenset())
        assert has_effective_permission(db, no_scope, "documents:read") is False
    finally:
        db.close()


def test_revoked_role_grant_denies_permission(monkeypatch):
    db = make_db()
    try:
        tenant, account, principal = seed_identity(db, monkeypatch)
        permission = Permission(
            code="documents:read",
            description="Read ordinary documents",
            module="documents",
            is_active=True,
        )
        db.add(permission)
        db.flush()
        db.add(RolePermission(
            tenant_id=tenant.id,
            role="document_officer",
            permission_id=permission.id,
            granted_by_subject="governing-body",
            authority_ref="DECISION-TEST-004",
        ))
        db.add(RoleAssignment(
            tenant_id=tenant.id,
            user_id=account.id,
            role="document_officer",
            valid_from=datetime.now(timezone.utc) - timedelta(days=1),
            revoked_at=datetime.now(timezone.utc) - timedelta(minutes=1),
            revoked_by_subject="authorized-revoker",
            revocation_reason="Test revocation",
        ))
        db.flush()
        assert has_effective_permission(db, principal, "documents:read") is False
    finally:
        db.close()


def test_inactive_tenant_and_account_deny_permission(monkeypatch):
    db = make_db()
    try:
        tenant, account, principal = seed_identity(db, monkeypatch)
        tenant.is_active = False
        assert has_effective_permission(db, principal, "documents:read") is False
        tenant.is_active = True
        account.is_active = False
        assert has_effective_permission(db, principal, "documents:read") is False
    finally:
        db.close()
