from app.main import app
from app.routers.documents import router


def test_document_version_routes_are_registered():
    routes = {
        (route.path, tuple(sorted(route.methods or [])))
        for route in router.routes
    }
    assert ("/documents/{document_uuid}/versions", ("GET",)) in routes
    assert ("/documents/{document_uuid}/versions/{version_uuid}", ("GET",)) in routes


def test_document_version_endpoints_require_bearer_authentication():
    schema = app.openapi()["paths"]
    operations = (
        schema["/api/v1/documents/{document_uuid}/versions"]["get"],
        schema["/api/v1/documents/{document_uuid}/versions/{version_uuid}"]["get"],
    )
    for operation in operations:
        assert operation["security"] == [{"HTTPBearer": []}]
