"""Private document storage primitives.

The filesystem adapter is development/test only. It is deliberately not wired
to HTTP upload/download routes. Production requires a reviewed private object
storage adapter and malware-scanning pipeline.
"""
from __future__ import annotations

import hashlib
import os
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import BinaryIO, Protocol

from app.settings import settings

try:
    import boto3
except ImportError:  # pragma: no cover - exercised only when S3 is configured
    boto3 = None


@dataclass(frozen=True)
class StoredObject:
    object_key: str
    size_bytes: int
    checksum_sha256: str


class DocumentStorage(Protocol):
    def put(self, stream: BinaryIO, *, max_bytes: int) -> StoredObject: ...
    def delete(self, object_key: str) -> None: ...


class StorageNotConfigured(RuntimeError):
    pass


class PrivateFilesystemStorage:
    """Private local adapter for isolated development and automated tests."""

    def __init__(self, root: str | Path):
        self.root = Path(root).expanduser().resolve()
        self.root.mkdir(parents=True, exist_ok=True, mode=0o700)
        os.chmod(self.root, 0o700)

    def _path(self, object_key: str) -> Path:
        # Object keys are server-generated UUIDs, never caller-supplied paths.
        try:
            parsed = uuid.UUID(object_key)
        except (ValueError, TypeError, AttributeError) as exc:
            raise ValueError("Invalid storage object key") from exc
        target = (self.root / str(parsed)).resolve()
        if target.parent != self.root:
            raise ValueError("Invalid storage object key")
        return target

    def put(self, stream: BinaryIO, *, max_bytes: int) -> StoredObject:
        if max_bytes <= 0:
            raise ValueError("max_bytes must be positive")
        object_key = str(uuid.uuid4())
        target = self._path(object_key)
        temporary = self._path(str(uuid.uuid4()))
        digest = hashlib.sha256()
        size = 0
        try:
            fd = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(fd, "wb") as output:
                while True:
                    chunk = stream.read(1024 * 1024)
                    if not chunk:
                        break
                    size += len(chunk)
                    if size > max_bytes:
                        raise ValueError("Document exceeds configured size limit")
                    digest.update(chunk)
                    output.write(chunk)
                output.flush()
                os.fsync(output.fileno())
            os.replace(temporary, target)
            os.chmod(target, 0o600)
            return StoredObject(object_key, size, digest.hexdigest())
        except Exception:
            temporary.unlink(missing_ok=True)
            target.unlink(missing_ok=True)
            raise

    def delete(self, object_key: str) -> None:
        self._path(object_key).unlink(missing_ok=True)


def get_document_storage() -> DocumentStorage:
    backend = settings.document_storage_backend.lower()
    if backend == "filesystem":
        if settings.app_env.lower() not in {"development", "test"}:
            raise StorageNotConfigured(
                "Filesystem document storage is forbidden outside development/test"
            )
        return PrivateFilesystemStorage(settings.document_storage_root)
    raise StorageNotConfigured(
        "Private document storage is not configured; uploads must remain disabled"
    )


class S3PrivateDocumentStorage:
    """S3-compatible private bucket adapter; bucket policy must deny public access."""

    def __init__(self, *, bucket: str, region: str | None = None,
                 endpoint_url: str | None = None, client=None):
        if not bucket:
            raise StorageNotConfigured("Private object storage bucket is required")
        if client is not None:
            self.client = client
        else:
            if boto3 is None:
                raise StorageNotConfigured("boto3 dependency is not installed")
            self.client = boto3.client(
                "s3", region_name=region, endpoint_url=endpoint_url
            )
        self.bucket = bucket

    def put(self, stream: BinaryIO, *, max_bytes: int) -> StoredObject:
        if max_bytes <= 0:
            raise ValueError("max_bytes must be positive")
        object_key = f"quarantine/{uuid.uuid4()}"
        digest = hashlib.sha256()
        size = 0
        # Stream bounded chunks; never trust a caller-supplied key or ACL.
        import tempfile
        with tempfile.SpooledTemporaryFile(max_size=8 * 1024 * 1024, mode="w+b") as body:
            while True:
                chunk = stream.read(1024 * 1024)
                if not chunk:
                    break
                size += len(chunk)
                if size > max_bytes:
                    raise ValueError("Document exceeds configured size limit")
                digest.update(chunk)
                body.write(chunk)
            body.seek(0)
            self.client.put_object(
                Bucket=self.bucket,
                Key=object_key,
                Body=body,
                ContentLength=size,
                ServerSideEncryption="AES256",
                Metadata={"sha256": digest.hexdigest()},
            )
        return StoredObject(object_key, size, digest.hexdigest())

    def delete(self, object_key: str) -> None:
        prefix, separator, identifier = object_key.partition("/")
        if prefix != "quarantine" or not separator:
            raise ValueError("Invalid storage object key")
        try:
            parsed = uuid.UUID(identifier)
        except (ValueError, TypeError, AttributeError) as exc:
            raise ValueError("Invalid storage object key") from exc
        self.client.delete_object(Bucket=self.bucket, Key=f"quarantine/{parsed}")


def get_document_storage() -> DocumentStorage:
    backend = settings.document_storage_backend.lower()
    if backend == "filesystem":
        if settings.app_env.lower() not in {"development", "test"}:
            raise StorageNotConfigured(
                "Filesystem document storage is forbidden outside development/test"
            )
        return PrivateFilesystemStorage(settings.document_storage_root)
    if backend == "s3":
        if not settings.document_storage_bucket:
            raise StorageNotConfigured("Private object storage bucket is not configured")
        return S3PrivateDocumentStorage(
            bucket=settings.document_storage_bucket,
            region=settings.document_storage_region,
            endpoint_url=settings.document_storage_endpoint_url,
        )
    raise StorageNotConfigured(
        "Private document storage is not configured; uploads must remain disabled"
    )
