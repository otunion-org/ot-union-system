from app.schemas import INNOVATION_MODULES, InnovationRecordCreate, LegalRecordCreate


def test_restored_innovation_workspace_keys_are_available():
    assert {"command", "compliance", "disputes", "safetyhub", "insights", "signatures", "transparency", "newsroom", "performance", "knowledge", "circlepulse"}.issubset(INNOVATION_MODULES)


def test_innovation_payload_schema_accepts_workspace_record():
    record = InnovationRecordCreate(module_key="compliance", title="Гэрээний хэрэгжилтийн хяналт")
    assert record.status == "new"
    assert record.payload == {}


def test_legal_record_schema_rejects_unknown_form_code():
    try:
        LegalRecordCreate(form_code="UNKNOWN", form_name="Тест")
    except Exception:
        return
    raise AssertionError("Unknown legal form codes must be rejected")
