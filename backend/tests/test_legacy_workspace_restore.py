from app.schemas import INNOVATION_MODULES, InnovationRecordCreate, LegalRecordCreate
from app.security import Principal, ROLE_SCOPES, enforce_circle_scope
import uuid
import pytest
from fastapi import HTTPException


def test_twelve_innovation_workspace_keys_are_available():
    assert len(INNOVATION_MODULES) == 12
    assert {"command", "compliance", "disputes", "safetyhub", "tasks", "insights", "signatures", "transparency", "newsroom", "performance", "knowledge", "circlepulse"} == INNOVATION_MODULES


def test_innovation_payload_schema_accepts_workspace_record():
    record = InnovationRecordCreate(module_key="compliance", title="Гэрээний хэрэгжилтийн хяналт")
    assert record.status == "new"
    assert record.payload == {}


def test_legal_record_schema_rejects_unknown_form_code():
    with pytest.raises(Exception):
        LegalRecordCreate(form_code="UNKNOWN", form_name="Тест")


def test_circle_leader_has_read_only_innovation_access():
    assert "innovation:read" in ROLE_SCOPES["circle_leader"]
    assert "innovation:write" not in ROLE_SCOPES["circle_leader"]


def test_circle_leader_is_limited_to_signed_circle_claim():
    assigned = uuid.uuid4()
    principal = Principal(subject="leader", tenant_id=str(uuid.uuid4()), scopes=frozenset(), roles=frozenset({"circle_leader"}), circle_id=str(assigned))
    assert enforce_circle_scope(principal) == assigned
    with pytest.raises(HTTPException) as exc:
        enforce_circle_scope(principal, uuid.uuid4())
    assert exc.value.status_code == 403


def test_circle_leader_without_circle_claim_is_denied():
    principal = Principal(subject="leader", tenant_id=str(uuid.uuid4()), scopes=frozenset(), roles=frozenset({"circle_leader"}))
    with pytest.raises(HTTPException) as exc:
        enforce_circle_scope(principal)
    assert exc.value.status_code == 403
