import uuid

import pytest
from fastapi import HTTPException
from sqlalchemy.dialects import sqlite

from app.routers.members import get_member, list_members, router
from app.security import Principal


class FakeResult:
    statement = None
    def all(self):
        return []


class FakeDB:
    def __init__(self):
        self.result = FakeResult()
    def scalars(self, statement):
        self.result.statement = statement
        return self.result
    def scalar(self, statement):
        self.result.statement = statement
        return None


def test_member_directory_router_is_read_only():
    methods = {method for route in router.routes for method in (route.methods or set()) if method not in {"HEAD", "OPTIONS"}}
    assert methods == {"GET"}


def test_member_directory_query_is_tenant_circle_and_page_scoped():
    circle = uuid.UUID("22222222-2222-4222-8222-222222222222")
    db = FakeDB()
    result = list_members(
        q="OT-001", status="active", circle_id=circle, offset=20, limit=25,
        principal=Principal(subject="leader", tenant_id="11111111-1111-4111-8111-111111111111", scopes=frozenset({"members:read"})),
        db=db,
    )
    compiled = db.result.statement.compile(dialect=sqlite.dialect())
    sql, params = str(compiled), compiled.params
    assert result == []
    assert "members.tenant_id" in sql and "members.circle_id" in sql
    assert "members.status" in sql and "members.membership_number" in sql
    assert "LIMIT" in sql and "OFFSET" in sql
    assert 25 in params.values() and 20 in params.values()


def test_circle_leader_directory_is_limited_to_assigned_circle():
    circle = uuid.UUID("22222222-2222-4222-8222-222222222222")
    db = FakeDB()
    list_members(
        q=None, status=None, circle_id=None, offset=0, limit=50,
        principal=Principal(subject="leader", tenant_id="11111111-1111-4111-8111-111111111111",
            scopes=frozenset({"members:read"}), roles=frozenset({"circle_leader"}), circle_id=str(circle)),
        db=db,
    )
    compiled = db.result.statement.compile(dialect=sqlite.dialect())
    assert "members.circle_id" in str(compiled)
    assert circle in compiled.params.values()


def test_member_detail_hides_records_outside_assigned_circle():
    principal = Principal(subject="leader", tenant_id="11111111-1111-4111-8111-111111111111",
        scopes=frozenset({"members:read"}), roles=frozenset({"circle_leader"}),
        circle_id="22222222-2222-4222-8222-222222222222")
    with pytest.raises(HTTPException) as error:
        get_member(uuid.UUID("33333333-3333-4333-8333-333333333333"), principal=principal, db=FakeDB())
    assert error.value.status_code == 404
