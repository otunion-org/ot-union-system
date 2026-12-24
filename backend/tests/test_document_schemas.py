from pydantic import ValidationError

from app.schemas import DocumentCreate, DocumentVersionCreate


def test_document_create_accepts_mongolian_number_and_internal_classification():
    payload = DocumentCreate(
        document_number="ҮЭХ/2026/001",
        title="Хурлын тэмдэглэл",
        direction="internal",
        document_type="minutes",
    )
    assert payload.classification == "internal"


def test_document_create_rejects_unknown_direction():
    try:
        DocumentCreate(
            document_number="DOC-1",
            title="Test",
            direction="sideways",
            document_type="report",
        )
    except Exception:
        return
    raise AssertionError("Invalid direction must be rejected")


def test_document_version_accepts_change_note_only():
    payload = DocumentVersionCreate(change_note="Засварласан хувилбар")
    assert payload.change_note == "Засварласан хувилбар"


def test_document_version_rejects_client_supplied_storage_metadata():
    try:
        DocumentVersionCreate(
            change_note="Хувилбар",
            file_object_key="public/path.pdf",
            checksum_sha256="a" * 64,
        )
    except ValidationError:
        return
    raise AssertionError("Storage key and checksum must be server-managed")
