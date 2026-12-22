import uuid

from sqlalchemy.dialects import sqlite

from app.routers.members import list_members
from app.security import Principal


class FakeScalars:
    def __init__(self):
        self.statement = None

    def all(self):
        return []


class FakeDB:
    def __init__(self):
        self.result = FakeScalars()

    def scalars(self, statement):
        self.result.statement = statement
        return self.result


def test_member_directory_filters_and_limits_read_only_query():
    tenant_id = "11111111-1111-4111-8111-111111111111"
    circle_id = uuid.UUID("22222222-2222-4222-8222-222222222222")
    db = FakeDB()

    result = list_members(
        q="OT-001",
        status="active",
        circle_id=circle_id,
        offset=20,
        limit=25,
        principal=Principal(
            subject="union-leader",
            tenant_id=tenant_id,
            scopes=frozenset({"members:read"}),
        ),
        db=db,
    )

    sql = str(db.result.statement.compile(dialect=sqlite.dialect()))
    params = db.result.statement.compile(dialect=sqlite.dialect()).params

    assert result == []
    assert "members.tenant_id" in sql
    assert "lower(members.membership_number) LIKE lower(?)" in sql
    assert "members.status" in sql
    assert "members.circle_id" in sql
    assert "LIMIT" in sql
    assert "OFFSET" in sql
    assert 25 in params.values()
    assert 20 in params.values()
