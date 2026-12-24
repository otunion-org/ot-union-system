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



def test_document_http_pdf_upload_is_scanned_and_file_key_is_not_exposed(api, monkeypatch, tmp_path):
    from app.routers import documents as document_routes
    from app.storage import PrivateFilesystemStorage

    class CleanScanner:
        def scan(self, stream):
            assert stream.read().startswith(b"%PDF-")

    client, tenant_id = api
    set_principal(tenant_id, {"documents:read", "documents:write"})
    storage = PrivateFilesystemStorage(tmp_path / "private")
    monkeypatch.setattr(document_routes, "get_document_storage", lambda: storage)
    monkeypatch.setattr(document_routes, "get_malware_scanner", lambda: CleanScanner())

    created = client.post(
        "/api/v1/documents",
        json={
            "document_number": "ҮЭХ/2026/HTTP-FILE-01",
            "title": "PDF файлтай албан бичиг",
            "direction": "incoming",
            "document_type": "letter",
        },
    )
    assert created.status_code == 201
    response = client.post(
        f"/api/v1/documents/{created.json()['id']}/files",
        data={"change_note": "Анхны PDF хувилбар"},
        files={"file": ("incoming.pdf", b"%PDF-1.7\\nOT UNION test", "application/pdf")},
    )

    assert response.status_code == 201
    assert response.json()["version_number"] == 2
    assert response.json()["checksum_sha256"]
    assert "file_object_key" not in response.json()
    assert len(list((tmp_path / "private" / "clean").iterdir())) == 1
    assert list((tmp_path / "private" / "quarantine").iterdir()) == []

    downloaded = client.get(
        f"/api/v1/documents/{created.json()['id']}/versions/{response.json()['id']}/download"
    )
    assert downloaded.status_code == 200
    assert downloaded.content == b"%PDF-1.7\\nOT UNION test"
    assert downloaded.headers["content-type"] == "application/pdf"
    assert downloaded.headers["cache-control"] == "private, no-store"
    assert "file_object_key" not in downloaded.headers


def test_document_http_rejects_non_pdf_upload_before_storage(api, monkeypatch, tmp_path):
    from app.routers import documents as document_routes
    from app.storage import PrivateFilesystemStorage

    client, tenant_id = api
    set_principal(tenant_id, {"documents:read", "documents:write"})
    storage = PrivateFilesystemStorage(tmp_path / "private")
    monkeypatch.setattr(document_routes, "get_document_storage", lambda: storage)

    created = client.post(
        "/api/v1/documents",
        json={
            "document_number": "ҮЭХ/2026/HTTP-FILE-02",
            "title": "PDF биш файл",
            "direction": "incoming",
            "document_type": "letter",
        },
    )
    response = client.post(
        f"/api/v1/documents/{created.json()['id']}/files",
        data={"change_note": "Татгалзах файл"},
        files={"file": ("fake.pdf", b"not a pdf", "application/pdf")},
    )

    assert response.status_code == 415
    assert list((tmp_path / "private" / "quarantine").iterdir()) == []
