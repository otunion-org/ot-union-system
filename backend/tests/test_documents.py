import uuid
from datetime import datetime, timezone

import pytest
from pydantic import ValidationError

from app.schemas import DocumentCreate, DocumentStatusUpdate


def test_document_create_accepts_supported_directions_and_fields():
    payload = DocumentCreate(
        document_id="IR-2026-001",
        direction="incoming",
        subject="Албан бичгийн туршилт",
        organization="Тест байгууллага",
        owner_subject="test-user",
        due_at=datetime(2026, 12, 30, tzinfo=timezone.utc),
    )
    assert payload.direction == "incoming"
    assert payload.document_id == "IR-2026-001"


def test_document_create_rejects_invalid_direction():
    with pytest.raises(ValidationError):
        DocumentCreate(document_id="D-1", direction="other", subject="Тест")


def test_document_status_is_restricted_to_supported_values():
    assert DocumentStatusUpdate(status="closed").status == "closed"
    with pytest.raises(ValidationError):
        DocumentStatusUpdate(status="deleted")
