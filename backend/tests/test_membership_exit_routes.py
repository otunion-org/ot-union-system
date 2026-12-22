from app.main import app
from app.routers.membership_exit import router


def test_membership_exit_routes_are_registered():
    routes = {(route.path, tuple(sorted(route.methods or []))) for route in router.routes}
    assert ("/membership-exit-requests", ("POST",)) in routes
    assert ("/membership-exit-requests/me", ("GET",)) in routes
    assert ("/membership-exit-requests/pending", ("GET",)) in routes
    assert ("/membership-exit-requests/{request_id}/review", ("POST",)) in routes
    assert ("/membership-exit-requests/{request_id}/withdraw", ("POST",)) in routes


def test_membership_exit_routes_require_bearer_authentication():
    paths = app.openapi()["paths"]
    operations = [
        paths["/api/v1/membership-exit-requests"]["post"],
        paths["/api/v1/membership-exit-requests/me"]["get"],
        paths["/api/v1/membership-exit-requests/pending"]["get"],
        paths["/api/v1/membership-exit-requests/{request_id}/review"]["post"],
        paths["/api/v1/membership-exit-requests/{request_id}/withdraw"]["post"],
    ]
    for operation in operations:
        assert operation["security"] == [{"HTTPBearer": []}]
