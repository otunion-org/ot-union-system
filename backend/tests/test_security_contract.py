import uuid

import pytest
from fastapi import HTTPException

from app.security import Principal, enforce_circle_scope


def test_principal_scopes_are_immutable():
    principal = Principal(subject="test-subject", tenant_id="tenant-1", scopes=frozenset({"members:read"}))
    assert "members:read" in principal.scopes
    assert "members:write" not in principal.scopes


def test_circle_leader_must_have_assigned_circle():
    principal = Principal(
        subject="leader-1",
        tenant_id="tenant-1",
        scopes=frozenset(),
        roles=frozenset({"circle_leader"}),
    )
    with pytest.raises(HTTPException) as error:
        enforce_circle_scope(principal)
    assert error.value.status_code == 403


def test_circle_leader_is_bound_to_assigned_circle():
    assigned = uuid.uuid4()
    principal = Principal(
        subject="leader-1",
        tenant_id="tenant-1",
        scopes=frozenset(),
        roles=frozenset({"circle_leader"}),
        circle_id=str(assigned),
    )
    assert enforce_circle_scope(principal) == assigned


def test_circle_leader_cannot_request_another_circle():
    assigned = uuid.uuid4()
    other = uuid.uuid4()
    principal = Principal(
        subject="leader-1",
        tenant_id="tenant-1",
        scopes=frozenset(),
        roles=frozenset({"circle_leader"}),
        circle_id=str(assigned),
    )
    with pytest.raises(HTTPException) as error:
        enforce_circle_scope(principal, other)
    assert error.value.status_code == 403


def test_non_circle_leader_scope_is_not_overridden():
    requested = uuid.uuid4()
    principal = Principal(
        subject="secretary-1",
        tenant_id="tenant-1",
        scopes=frozenset(),
        roles=frozenset({"secretary"}),
    )
    assert enforce_circle_scope(principal, requested) == requested
