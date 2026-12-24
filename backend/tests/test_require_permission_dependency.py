from datetime import datetime, timedelta, timezone

import pytest
from fastapi import HTTPException

from app.authorization import require_permission
from app.authorization_models import RolePermission
from app.models import RoleAssignment
from test_database_authorization_edge_cases import (
    add_identity,
    add_permission,
    make_db,
)


def grant_document_read(db, tenant, account, *, role="document_reader"):
    permission = add_permission(db)
    db.add(RoleAssignment(
        tenant_id=tenant.id,
        user_id=account.id,
        role=role,
        valid_from=datetime.now(timezone.utc) - timedelta(minutes=1),
    ))
    db.add(RolePermission(
        tenant_id=tenant.id,
        role=role,
        permission_id=permission.id,
        granted_by_subject="authorized-body",
        authority_ref="DECISION-RBAC-TEST",
    ))
    db.flush()


def test_permission_dependency_denies_token_scope_without_database_grant(monkeypatch):
    db = make_db()
    try:
        tenant, account, principal = add_identity(db, monkeypatch)
        dependency = require_permission("documents:read")

        with pytest.raises(HTTPException) as error:
            dependency(principal=principal, db=db)

        assert error.value.status_code == 403
    finally:
        db.close()


def test_permission_dependency_accepts_matching_active_database_grant(monkeypatch):
    db = make_db()
    try:
        tenant, account, principal = add_identity(db, monkeypatch)
        grant_document_read(db, tenant, account)
        dependency = require_permission("documents:read")

        assert dependency(principal=principal, db=db) == principal
    finally:
        db.close()


def test_permission_dependency_denies_database_grant_without_token_scope(monkeypatch):
    db = make_db()
    try:
        tenant, account, principal = add_identity(db, monkeypatch)
        grant_document_read(db, tenant, account)
        no_scope_principal = principal.__class__(
            subject=principal.subject,
            tenant_id=principal.tenant_id,
            scopes=frozenset(),
        )
        dependency = require_permission("documents:read")

        with pytest.raises(HTTPException) as error:
            dependency(principal=no_scope_principal, db=db)

        assert error.value.status_code == 403
    finally:
        db.close()
