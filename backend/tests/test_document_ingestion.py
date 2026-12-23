from io import BytesIO

import pytest

from app.malware_scanning import (
    MalwareScannerUnavailable,
    ScanResult,
    ScanStatus,
    UnconfiguredMalwareScanner,
)
from app.storage import LocalPrivateStorage
from app.document_ingestion import (
    DocumentRejected,
    QuarantinedDocumentIngestor,
    detect_preview_media_type,
)


PDF = b"%PDF-1.7\nexample document bytes"


class CleanScanner:
    def scan(self, source):
        source.seek(0)
        assert source.read(5) == b"%PDF-"
        source.seek(0)
        return ScanResult(
            status=ScanStatus.CLEAN,
            engine="unit-test-scanner",
            signature_version="test-signatures",
        )


def make_ingestor(tmp_path, scanner, max_bytes=4096):
    quarantine = LocalPrivateStorage(tmp_path / "quarantine")
    approved = LocalPrivateStorage(tmp_path / "approved")
    return quarantine, approved, QuarantinedDocumentIngestor(
        quarantine, approved, scanner, max_bytes
    )


def test_promotes_only_clean_scanned_file_and_cleans_quarantine(tmp_path):
    quarantine, approved, ingestor = make_ingestor(tmp_path, CleanScanner())
    result = ingestor.ingest(BytesIO(PDF))

    assert result.media_type == "application/pdf"
    assert result.scan.engine == "unit-test-scanner"
    assert approved.verify(result.stored.key, result.stored.sha256, result.stored.byte_size)
    assert list(quarantine.root.iterdir()) == []


def test_unconfigured_scanner_fails_closed_and_cleans_quarantine(tmp_path):
    quarantine, approved, ingestor = make_ingestor(tmp_path, UnconfiguredMalwareScanner())

    with pytest.raises(MalwareScannerUnavailable):
        ingestor.ingest(BytesIO(PDF))

    assert list(quarantine.root.iterdir()) == []
    assert list(approved.root.iterdir()) == []


def test_rejects_unknown_file_signature_and_cleans_quarantine(tmp_path):
    quarantine, approved, ingestor = make_ingestor(tmp_path, CleanScanner())

    with pytest.raises(DocumentRejected, match="Unsupported"):
        ingestor.ingest(BytesIO(b"not a supported document"))

    assert list(quarantine.root.iterdir()) == []
    assert list(approved.root.iterdir()) == []


def test_rejects_oversized_file(tmp_path):
    _, approved, ingestor = make_ingestor(tmp_path, CleanScanner(), max_bytes=8)

    with pytest.raises(ValueError, match="size limit"):
        ingestor.ingest(BytesIO(PDF))

    assert list(approved.root.iterdir()) == []


def test_quarantine_and_approved_storage_must_be_separate(tmp_path):
    storage = LocalPrivateStorage(tmp_path / "same")

    with pytest.raises(ValueError, match="separate"):
        QuarantinedDocumentIngestor(storage, storage, CleanScanner(), 1024)


@pytest.mark.parametrize(
    ("payload", "expected"),
    [
        (b"%PDF-1.4\n", "application/pdf"),
        (b"\x89PNG\r\n\x1a\nrest", "image/png"),
        (b"\xff\xd8\xffrest", "image/jpeg"),
    ],
)
def test_detects_supported_signatures(payload, expected):
    assert detect_preview_media_type(BytesIO(payload)) == expected
