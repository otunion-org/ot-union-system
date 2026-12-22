import uuid

from sqlalchemy.dialects import sqlite

from app.routers.circles import circle_summary
from app.security import Principal


class FakeRow:
    def __init__(self, circle_id):
        self.id = circle_id
        self.code = "01"
        self.name = "Тойрог 1"
        self.is_active = True
        self.members_total = 15
        self.members_active = 12
        self.members_pending = 3


class FakeResult:
    def __init__(self, rows):
        self._rows = rows

    def all(self):
        return self._rows


class FakeDB:
    def __init__(self, rows):
        self.rows = rows
        self.statement = None

    def execute(self, statement):
        self.statement = statement
        return FakeResult(self.rows)


def test_circle_summary_returns_tenant_scoped_aggregate_counts():
    tenant_id = "11111111-1111-4111-8111-111111111111"
    circle_id = uuid.UUID("22222222-2222-4222-8222-222222222222")
    db = FakeDB([FakeRow(circle_id)])

    result = circle_summary(
        principal=Principal(
            subject="union-leader",
            tenant_id=tenant_id,
            scopes=frozenset({"circles:read"}),
        ),
        db=db,
    )

    sql = str(db.statement.compile(dialect=sqlite.dialect()))
    params = db.statement.compile(dialect=sqlite.dialect()).params

    assert result == [{
        "circle_id": circle_id,
        "code": "01",
        "name": "Тойрог 1",
        "is_active": True,
        "members_total": 15,
        "members_active": 12,
        "members_pending": 3,
    }]
    assert "circles.tenant_id" in sql
    assert "members.tenant_id" in sql
    assert tenant_id in {str(value) for value in params.values()}
    assert "GROUP BY" in sql.upper()
    assert "LIMIT" in sql.upper()
