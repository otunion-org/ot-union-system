from app.routers.documents import router


def test_document_acl_routes_are_registered():
    routes = {(route.path, tuple(sorted(route.methods or []))) for route in router.routes}
    assert ("/documents/{document_uuid}/permissions", ("GET",)) in routes
    assert ("/documents/{document_uuid}/permissions", ("POST",)) in routes
    assert ("/documents/{document_uuid}/permissions/{permission_uuid}", ("DELETE",)) in routes
