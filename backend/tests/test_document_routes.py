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
