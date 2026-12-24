import uuid

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app.models import Tenant
from app.security import Principal, get_current_principal


@pytest.fixture()
def api():
    engine = create_engine(
        "sqlite+pysqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    with Session(engine, expire_on_commit=False) as db:
        tenant = Tenant(name="Integration tenant", slug="integration-tenant")
        db.add(tenant)
        db.commit()
        tenant_id = tenant.id

    def override_db():
        with Session(engine, expire_on_commit=False) as db:
            yield db

    app.dependency_overrides[get_db] = override_db
    try:
        with TestClient(app) as client:
            yield client, tenant_id
    finally:
        app.dependency_overrides.clear()
        Base.metadata.drop_all(engine)
        engine.dispose()


def set_principal(tenant_id, scopes):
    principal = Principal(
        subject="http-test-user",
        tenant_id=str(tenant_id),
        scopes=frozenset(scopes),
    )
    app.dependency_overrides[get_current_principal] = lambda: principal


def test_document_http_create_and_list_are_tenant_scoped(api):
    client, tenant_id = api
    set_principal(tenant_id, {"documents:read", "documents:write"})

    response = client.post(
        "/api/v1/documents",
        json={
            "document_number": "ҮЭХ/2026/HTTP-01",
            "title": "Интеграцийн туршилтын баримт",
            "direction": "internal",
            "document_type": "minutes",
        },
    )
    assert response.status_code == 201
    assert response.json()["status"] == "draft"

    listed = client.get("/api/v1/documents")
    assert listed.status_code == 200
    assert [item["document_number"] for item in listed.json()] == ["ҮЭХ/2026/HTTP-01"]


def test_document_http_write_requires_write_scope(api):
    client, tenant_id = api
    set_principal(tenant_id, {"documents:read"})

    response = client.post(
        "/api/v1/documents",
        json={
            "document_number": "ҮЭХ/2026/HTTP-02",
            "title": "Эрхийн шалгалт",
            "direction": "internal",
            "document_type": "minutes",
        },
    )
    assert response.status_code == 403
    assert response.json()["detail"] == "Insufficient scope"


def test_document_http_rejects_client_supplied_storage_metadata(api):
    client, tenant_id = api
    set_principal(tenant_id, {"documents:read", "documents:write"})

    created = client.post(
        "/api/v1/documents",
        json={
            "document_number": "ҮЭХ/2026/HTTP-03",
            "title": "Хувийн хадгалалтын хамгаалалт",
            "direction": "internal",
            "document_type": "minutes",
        },
    )
    assert created.status_code == 201
    document_id = created.json()["id"]

    response = client.post(
        f"/api/v1/documents/{document_id}/versions",
        json={"change_note": "Шинэ хувилбар", "file_object_key": "public/secret.pdf"},
    )
    assert response.status_code == 422
