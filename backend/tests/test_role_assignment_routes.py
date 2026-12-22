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


def test_role_assignment_endpoints_require_authentication_and_scopes():
    schema = app.openapi()["paths"]
    list_operation = schema["/api/v1/role-assignments"]["get"]
    grant_operation = schema["/api/v1/role-assignments"]["post"]
    revoke_operation = schema["/api/v1/role-assignments/{assignment_id}/revoke"]["post"]

    for operation in (list_operation, grant_operation, revoke_operation):
        assert operation["security"] == [{"HTTPBearer": []}]

    assert "roles:read" in str(list_operation["responses"])
    assert "roles:write" in str(grant_operation["responses"])
    assert "roles:write" in str(revoke_operation["responses"])
