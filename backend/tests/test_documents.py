import uuid
from datetime import datetime, timezone

import pytest
from pydantic import ValidationError

from app.schemas import DocumentCreate, DocumentDeadlineSummary, DocumentOwnerUpdate, DocumentStatusUpdate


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
    assert payload.reply_to_document_id is None


def test_document_create_rejects_invalid_direction():
    with pytest.raises(ValidationError):
        DocumentCreate(document_id="D-1", direction="other", subject="Тест")


def test_document_status_is_restricted_to_supported_values():
    assert DocumentStatusUpdate(status="closed").status == "closed"
    with pytest.raises(ValidationError):
        DocumentStatusUpdate(status="deleted")



def test_document_owner_update_accepts_subject_or_unassigned():
    assert DocumentOwnerUpdate(owner_subject="operator-1").owner_subject == "operator-1"
    assert DocumentOwnerUpdate(owner_subject=None).owner_subject is None


def test_document_owner_update_rejects_empty_subject():
    with pytest.raises(ValidationError):
        DocumentOwnerUpdate(owner_subject="")



def test_document_deadline_summary_schema():
    summary = DocumentDeadlineSummary(
        total_open=12,
        overdue=2,
        due_today=1,
        due_within_7_days=4,
        without_due_date=3,
    )
    assert summary.overdue == 2
    assert summary.total_open == 12
