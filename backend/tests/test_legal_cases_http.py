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
    engine = create_engine("sqlite+pysqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    with Session(engine) as db:
        tenant = Tenant(name="Legal test tenant", slug=f"legal-{uuid.uuid4().hex[:10]}")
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
    principal = Principal(subject="legal-test-user", tenant_id=str(tenant_id), scopes=frozenset(scopes))
    app.dependency_overrides[get_current_principal] = lambda: principal


def payload(case_number="LEGAL-2026-001"):
    return {
        "case_number": case_number,
        "category": "labour_dispute",
        "title": "Хөдөлмөрийн маргааны бүртгэл",
        "summary": "Анхан шатны бүртгэл. Нууц болон шаардлагагүй хувийн мэдээлэл оруулахгүй.",
    }


def test_legal_case_create_and_append_only_timeline(api):
    client, tenant_id = api
    set_principal(tenant_id, {"legal:read", "legal:write"})
    created = client.post("/api/v1/legal-cases", json=payload())
    assert created.status_code == 201
    case_id = created.json()["id"]
    assert created.json()["confidentiality"] == "restricted"
    assert created.json()["status"] == "open"

    event = client.post(f"/api/v1/legal-cases/{case_id}/events", json={
        "event_type": "hearing", "note": "Урьдчилсан хэлэлцүүлгийн тов бүртгэв."
    })
    assert event.status_code == 201
    events = client.get(f"/api/v1/legal-cases/{case_id}/events")
    assert events.status_code == 200
    assert [x["event_type"] for x in events.json()] == ["hearing", "note"]

    changed = client.patch(f"/api/v1/legal-cases/{case_id}/status", json={"status": "closed"})
    assert changed.status_code == 200
    assert changed.json()["closed_at"] is not None


def test_legal_case_write_requires_scope(api):
    client, tenant_id = api
    set_principal(tenant_id, {"legal:read"})
    response = client.post("/api/v1/legal-cases", json=payload())
    assert response.status_code == 403


def test_legal_case_records_are_tenant_scoped(api):
    client, tenant_id = api
    set_principal(tenant_id, {"legal:read", "legal:write"})
    created = client.post("/api/v1/legal-cases", json=payload("LEGAL-2026-002"))
    case_id = created.json()["id"]

    other_tenant = uuid.uuid4()
    set_principal(other_tenant, {"legal:read", "legal:write"})
    assert client.get(f"/api/v1/legal-cases/{case_id}").status_code == 404
    assert client.get("/api/v1/legal-cases").json() == []


def test_legal_case_rejects_extra_fields(api):
    client, tenant_id = api
    set_principal(tenant_id, {"legal:read", "legal:write"})
    data = payload()
    data["opened_by"] = "forged-user"
    assert client.post("/api/v1/legal-cases", json=data).status_code == 422
