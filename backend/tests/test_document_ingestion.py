import io

import pytest

from app.document_ingestion import DocumentIngestionService, InvalidDocument
from app.malware import MalwareDetected, MalwareScanUnavailable
from app.storage import PrivateFilesystemStorage


class CleanScanner:
    def scan(self, stream):
        assert stream.read().startswith(b"%PDF-")


class InfectedScanner:
    def scan(self, stream):
        stream.read()
        raise MalwareDetected("test signature detected")


class OfflineScanner:
    def scan(self, stream):
        stream.read()
        raise MalwareScanUnavailable("scanner unavailable")


def test_clean_pdf_is_promoted_from_quarantine_to_private_clean_storage(tmp_path):
    storage = PrivateFilesystemStorage(tmp_path / "private")
    payload = b"%PDF-1.7\nOT UNION controlled test document"
    result = DocumentIngestionService(storage, CleanScanner(), 1024).ingest_pdf(io.BytesIO(payload))

    assert result.object_key.startswith("clean/")
    assert storage.open(result.object_key).read() == payload
    assert list((tmp_path / "private" / "quarantine").iterdir()) == []


def test_invalid_file_is_rejected_before_storage(tmp_path):
    storage = PrivateFilesystemStorage(tmp_path / "private")
    with pytest.raises(InvalidDocument):
        DocumentIngestionService(storage, CleanScanner(), 1024).ingest_pdf(
            io.BytesIO(b"not a pdf")
        )
    assert list((tmp_path / "private" / "quarantine").iterdir()) == []


def test_infected_pdf_is_never_promoted(tmp_path):
    storage = PrivateFilesystemStorage(tmp_path / "private")
    with pytest.raises(MalwareDetected):
        DocumentIngestionService(storage, InfectedScanner(), 1024).ingest_pdf(
            io.BytesIO(b"%PDF-1.7\nmalware test")
        )
    assert list((tmp_path / "private" / "clean").iterdir()) == []
    assert len(list((tmp_path / "private" / "quarantine").iterdir())) == 1


def test_unavailable_scanner_fails_closed_and_leaves_file_quarantined(tmp_path):
    storage = PrivateFilesystemStorage(tmp_path / "private")
    with pytest.raises(MalwareScanUnavailable):
        DocumentIngestionService(storage, OfflineScanner(), 1024).ingest_pdf(
            io.BytesIO(b"%PDF-1.7\nscan unavailable")
        )
    assert list((tmp_path / "private" / "clean").iterdir()) == []
    assert len(list((tmp_path / "private" / "quarantine").iterdir())) == 1


def test_pdf_upload_respects_configured_size_limit(tmp_path):
    storage = PrivateFilesystemStorage(tmp_path / "private")
    with pytest.raises(ValueError, match="size limit"):
        DocumentIngestionService(storage, CleanScanner(), 8).ingest_pdf(
            io.BytesIO(b"%PDF-1.7\nmore than eight bytes")
        )
    assert list((tmp_path / "private" / "quarantine").iterdir()) == []
