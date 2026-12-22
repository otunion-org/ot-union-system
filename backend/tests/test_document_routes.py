from app.routers.documents import router


def test_document_routes_include_history_endpoint():
    routes = {
        (route.path, tuple(sorted(route.methods or [])))
        for route in router.routes
    }
    assert ("/documents", ("GET",)) in routes
    assert ("/documents", ("POST",)) in routes
    assert ("/documents/deadlines/summary", ("GET",)) in routes
    assert ("/documents/{document_uuid}/status", ("PATCH",)) in routes
    assert ("/documents/{document_uuid}/history", ("GET",)) in routes


def test_document_version_metadata_routes_are_registered_and_authenticated():
    from app.main import app
    from fastapi.routing import APIRoute
    from fastapi.security import HTTPBearer

    routes = {
        route.path: route
        for route in app.routes
        if isinstance(route, APIRoute)
    }
    assert "/api/v1/documents/{document_uuid}/versions" in routes
    assert "/api/v1/documents/{document_uuid}/versions/{version_uuid}" in routes
    assert any(isinstance(dep.call, HTTPBearer) for dep in routes[
        "/api/v1/documents/{document_uuid}/versions"
    ].dependant.dependencies)
