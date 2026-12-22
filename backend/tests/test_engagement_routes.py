from app.main import app
from app.routers.engagement import router


def test_engagement_routes_are_registered():
    routes = {(route.path, tuple(sorted(route.methods or []))) for route in router.routes}
    assert ("/engagement/me", ("GET",)) in routes
    assert ("/engagement/me/events", ("GET",)) in routes
    assert ("/engagement/events", ("POST",)) in routes
    assert ("/engagement/events/pending", ("GET",)) in routes
    assert ("/engagement/events/{event_id}/review", ("POST",)) in routes
    assert ("/engagement/reports/period", ("GET",)) in routes\n    assert ("/engagement/reports/management", ("GET",)) in routes


def test_engagement_endpoints_require_bearer_authentication():
    paths = app.openapi()["paths"]
    operations = [
        paths["/api/v1/engagement/me"]["get"],
        paths["/api/v1/engagement/me/events"]["get"],
        paths["/api/v1/engagement/events"]["post"],
        paths["/api/v1/engagement/events/pending"]["get"],
        paths["/api/v1/engagement/events/{event_id}/review"]["post"],
        paths["/api/v1/engagement/reports/period"]["get"],\n        paths["/api/v1/engagement/reports/management"]["get"],
    ]
    for operation in operations:
        assert operation["security"] == [{"HTTPBearer": []}]
