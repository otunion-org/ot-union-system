"""Quarantine-first document ingestion service.

This service is a library boundary only: it is not exposed as an HTTP route.
A file is copied into approved private storage only after size, signature,
malware-scan and read-back integrity checks pass.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import BinaryIO

from app.malware_scanning import MalwareScanner, ScanResult, require_clean_scan
from app.storage import LocalPrivateStorage, StoredObject


class DocumentRejected(ValueError):
    """The uploaded bytes failed an ingestion safety check."""


@dataclass(frozen=True)
class IngestedDocument:
    stored: StoredObject
    media_type: str
    scan: ScanResult


def detect_preview_media_type(source: BinaryIO) -> str:
    """Detect a narrow preview allowlist from bytes, never from the filename."""
    source.seek(0)
    header = source.read(16)
    source.seek(0)
    if header.startswith(b"%PDF-"):
        return "application/pdf"
    if header.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if header.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    raise DocumentRejected("Unsupported or unrecognized document content")


class QuarantinedDocumentIngestor:
    """Scan a private quarantine object before promoting immutable bytes."""

    def __init__(
        self,
        quarantine: LocalPrivateStorage,
        approved: LocalPrivateStorage,
        scanner: MalwareScanner,
        max_bytes: int,
    ) -> None:
        if max_bytes <= 0:
            raise ValueError("max_bytes must be positive")
        if quarantine.root == approved.root:
            raise ValueError("Quarantine and approved storage must be separate")
        self.quarantine = quarantine
        self.approved = approved
        self.scanner = scanner
        self.max_bytes = max_bytes

    def ingest(self, source: BinaryIO) -> IngestedDocument:
        quarantined = self.quarantine.put(source, max_bytes=self.max_bytes)
        promoted: StoredObject | None = None
        try:
            with self.quarantine.open(quarantined.key) as candidate:
                media_type = detect_preview_media_type(candidate)
                scan = require_clean_scan(self.scanner, candidate)
            with self.quarantine.open(quarantined.key) as candidate:
                promoted = self.approved.put(candidate, max_bytes=self.max_bytes)
            if (
                promoted.byte_size != quarantined.byte_size
                or promoted.sha256 != quarantined.sha256
                or not self.approved.verify(
                    promoted.key, quarantined.sha256, quarantined.byte_size
                )
            ):
                raise DocumentRejected("Promoted document failed integrity verification")
            return IngestedDocument(
                stored=promoted,
                media_type=media_type,
                scan=scan,
            )
        except Exception:
            if promoted is not None:
                self.approved.delete(promoted.key)
            raise
        finally:
            self.quarantine.delete(quarantined.key)
