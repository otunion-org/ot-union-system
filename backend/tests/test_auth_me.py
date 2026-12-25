from fastapi.testclient import TestClient

from app.main import app
from app.security import Principal, get_current_principal


def test_auth_me_returns_validated_principal_without_extra_identity_data():
    principal = Principal(
        subject="portal-test-user",
        tenant_id="00000000-0000-0000-0000-000000000123",
        scopes=frozenset({"documents:read", "meetings:read"}),
    )
    app.dependency_overrides[get_current_principal] = lambda: principal
    try:
        response = TestClient(app).get("/api/v1/auth/me")
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200
    assert response.json() == {
        "subject": "portal-test-user",
        "tenant_id": "00000000-0000-0000-0000-000000000123",
        "scopes": ["documents:read", "meetings:read"],
        "roles": [],
        "circle_id": None,
    }


def test_auth_me_is_not_public():
    response = TestClient(app).get("/api/v1/auth/me")

    assert response.status_code == 503
    assert response.json()["detail"] == "Identity provider is not configured"
