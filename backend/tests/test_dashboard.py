from app.routers.dashboard import dashboard_summary
from app.security import Principal


class FakeDB:
    def __init__(self):
        self.values = iter((12, 9, 3, 4))

    def scalar(self, statement):
        return next(self.values)


def test_dashboard_summary_returns_only_tenant_aggregate_counts():
    result = dashboard_summary(
        principal=Principal(
            subject="union-admin",
            tenant_id="11111111-1111-4111-8111-111111111111",
            scopes=frozenset({"dashboard:read"}),
        ),
        db=FakeDB(),
    )

    assert result == {
        "members_total": 12,
        "members_active": 9,
        "members_pending": 3,
        "circles_active": 4,
    }
