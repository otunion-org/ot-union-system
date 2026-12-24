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


def test_document_version_requires_sha256_length():
    payload = DocumentVersionCreate(change_note="Засварласан хувилбар", checksum_sha256="a" * 64)
    assert len(payload.checksum_sha256) == 64
