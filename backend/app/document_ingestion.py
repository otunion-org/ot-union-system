"""Private quarantine-first document ingestion service."""
from __future__ import annotations

from contextlib import closing
from typing import BinaryIO

from app.malware import ClamAVScanner, MalwareDetected
from app.storage import DocumentStorage, StoredObject


class InvalidDocument(RuntimeError):
    pass


class DocumentIngestionService:
    """Persist to quarantine, scan the stored bytes, then promote only clean files."""

    def __init__(self, storage: DocumentStorage, scanner: ClamAVScanner, max_bytes: int):
        if max_bytes <= 0:
            raise ValueError("max_bytes must be positive")
        self.storage = storage
        self.scanner = scanner
        self.max_bytes = max_bytes

    def ingest_pdf(self, stream: BinaryIO) -> StoredObject:
        # PDF magic is checked before any object is persisted. MIME and filename
        # are checked by the HTTP boundary, but are not treated as trustworthy.
        header = stream.read(5)
        if header != b"%PDF-":
            raise InvalidDocument("Only valid PDF documents are accepted")
        stream.seek(0)

        quarantined = self.storage.put(stream, max_bytes=self.max_bytes)
        try:
            with closing(self.storage.open(quarantined.object_key)) as stored_stream:
                self.scanner.scan(stored_stream)
        except MalwareDetected:
            # Keep infected content quarantined for controlled incident handling.
            raise

        clean_key = self.storage.promote(quarantined.object_key)
        return StoredObject(
            object_key=clean_key,
            size_bytes=quarantined.size_bytes,
            checksum_sha256=quarantined.checksum_sha256,
        )
