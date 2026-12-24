import datetime

import pytest
from pydantic import ValidationError

from app.schemas import DocumentCreate, DocumentStatusUpdate


def test_document_create_accepts_supported_types_and_bounds():
    payload = DocumentCreate(
        document_type="incoming",
        title="  Туршилтын албан бичиг  ",
        document_date=datetime.date(2026, 12, 24),
        summary="Жишээ",
    )
    assert payload.document_type == "incoming"
    assert payload.title.strip() == "Туршилтын албан бичиг"


def test_document_create_rejects_unknown_type_and_empty_title():
    with pytest.raises(ValidationError):
        DocumentCreate(document_type="unknown", title="Test", document_date=datetime.date.today())
    with pytest.raises(ValidationError):
        DocumentCreate(document_type="incoming", title=" ", document_date=datetime.date.today())


def test_document_status_is_restricted_to_workflow_values():
    assert DocumentStatusUpdate(status="resolved").status == "resolved"
    with pytest.raises(ValidationError):
        DocumentStatusUpdate(status="approved")
