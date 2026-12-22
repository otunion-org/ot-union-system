from app.main import app
from app.routers.role_assignments import router


def test_role_assignment_routes_are_registered():
    routes = {
        (route.path, tuple(sorted(route.methods or [])))
        for route in router.routes
    }
    assert ("/role-assignments", ("GET",)) in routes
    assert ("/role-assignments", ("POST",)) in routes
    assert ("/role-assignments/{assignment_id}/revoke", ("POST",)) in routes


def test_role_assignment_endpoints_require_bearer_authentication():
    schema = app.openapi()["paths"]
    operations = (
        schema["/api/v1/role-assignments"]["get"],
        schema["/api/v1/role-assignments"]["post"],
        schema["/api/v1/role-assignments/{assignment_id}/revoke"]["post"],
    )
    for operation in operations:
        assert operation["security"] == [{"HTTPBearer": []}]
