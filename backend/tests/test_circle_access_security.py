import uuid

import pytest
from fastapi import HTTPException

from app.security import Principal, enforce_circle_access, require_scope


TENANT_ID = "00000000-0000-0000-0000-000000000123"
CIRCLE_A = uuid.UUID("00000000-0000-0000-0000-000000000001")
CIRCLE_B = uuid.UUID("00000000-0000-0000-0000-000000000002")


def test_circle_leader_can_access_assigned_circle_member():
    principal = Principal(
        subject="leader-a",
        tenant_id=TENANT_ID,
        scopes=frozenset(),
        roles=frozenset({"circle_leader"}),
        circle_id=str(CIRCLE_A),
    )

    enforce_circle_access(principal, CIRCLE_A)


def test_circle_leader_cannot_access_another_circle_member():
    principal = Principal(
        subject="leader-a",
        tenant_id=TENANT_ID,
        scopes=frozenset(),
        roles=frozenset({"circle_leader"}),
        circle_id=str(CIRCLE_A),
    )

    with pytest.raises(HTTPException) as error:
        enforce_circle_access(principal, CIRCLE_B)

    assert error.value.status_code == 404


def test_unassigned_circle_leader_cannot_access_unassigned_member():
    principal = Principal(
        subject="leader-unassigned",
        tenant_id=TENANT_ID,
        scopes=frozenset(),
        roles=frozenset({"circle_leader"}),
    )

    with pytest.raises(HTTPException) as error:
        enforce_circle_access(principal, CIRCLE_A)

    assert error.value.status_code == 404


def test_non_circle_leader_is_not_restricted_by_circle_helper():
    principal = Principal(
        subject="chair",
        tenant_id=TENANT_ID,
        scopes=frozenset(),
        roles=frozenset({"union_chair"}),
    )

    enforce_circle_access(principal, CIRCLE_B)


def test_role_scope_grants_only_declared_permission():
    principal = Principal(
        subject="leader-a",
        tenant_id=TENANT_ID,
        scopes=frozenset(),
        roles=frozenset({"circle_leader"}),
        circle_id=str(CIRCLE_A),
    )

    dependency = require_scope("members:read")
    assert dependency(principal) is principal

    forbidden_dependency = require_scope("members:write")
    with pytest.raises(HTTPException) as error:
        forbidden_dependency(principal)

    assert error.value.status_code == 403
