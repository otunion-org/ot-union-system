"""Private document storage adapters with quarantine-first object lifecycle."""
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
except ImportError:  # pragma: no cover - only when S3 is configured
    boto3 = None


@dataclass(frozen=True)
class StoredObject:
    object_key: str
    size_bytes: int
    checksum_sha256: str


class DocumentStorage(Protocol):
    def put(self, stream: BinaryIO, *, max_bytes: int) -> StoredObject: ...
    def open(self, object_key: str) -> BinaryIO: ...
    def promote(self, object_key: str) -> str: ...
    def delete(self, object_key: str) -> None: ...


class StorageNotConfigured(RuntimeError):
    pass


def _validated_key(object_key: str, allowed_prefixes: set[str]) -> tuple[str, uuid.UUID]:
    prefix, separator, identifier = object_key.partition("/")
    if not separator or prefix not in allowed_prefixes:
        raise ValueError("Invalid storage object key")
    try:
        parsed = uuid.UUID(identifier)
    except (ValueError, TypeError, AttributeError) as exc:
        raise ValueError("Invalid storage object key") from exc
    return prefix, parsed


class PrivateFilesystemStorage:
    """Private local adapter for isolated development and automated tests."""

    def __init__(self, root: str | Path):
        self.root = Path(root).expanduser().resolve()
        self.root.mkdir(parents=True, exist_ok=True, mode=0o700)
        os.chmod(self.root, 0o700)
        for folder in ("quarantine", "clean"):
            target = self.root / folder
            target.mkdir(mode=0o700, exist_ok=True)
            os.chmod(target, 0o700)

    def _path(self, object_key: str, allowed_prefixes: set[str] | None = None) -> Path:
        prefix, identifier = _validated_key(
            object_key, allowed_prefixes or {"quarantine", "clean"}
        )
        target = (self.root / prefix / str(identifier)).resolve()
        if target.parent != (self.root / prefix).resolve():
            raise ValueError("Invalid storage object key")
        return target

    def put(self, stream: BinaryIO, *, max_bytes: int) -> StoredObject:
        if max_bytes <= 0:
            raise ValueError("max_bytes must be positive")
        object_key = f"quarantine/{uuid.uuid4()}"
        target = self._path(object_key)
        temporary = target.with_name(f".{uuid.uuid4()}.tmp")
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

    def open(self, object_key: str) -> BinaryIO:
        return self._path(object_key).open("rb")

    def promote(self, object_key: str) -> str:
        source = self._path(object_key, {"quarantine"})
        target_key = f"clean/{_validated_key(object_key, {'quarantine'})[1]}"
        target = self._path(target_key, {"clean"})
        if not source.is_file():
            raise FileNotFoundError("Quarantined document not found")
        os.replace(source, target)
        os.chmod(target, 0o600)
        return target_key

    def delete(self, object_key: str) -> None:
        self._path(object_key).unlink(missing_ok=True)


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
            self.client = boto3.client("s3", region_name=region, endpoint_url=endpoint_url)
        self.bucket = bucket

    def put(self, stream: BinaryIO, *, max_bytes: int) -> StoredObject:
        if max_bytes <= 0:
            raise ValueError("max_bytes must be positive")
        object_key = f"quarantine/{uuid.uuid4()}"
        digest = hashlib.sha256()
        size = 0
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

    def open(self, object_key: str) -> BinaryIO:
        _validated_key(object_key, {"quarantine", "clean"})
        return self.client.get_object(Bucket=self.bucket, Key=object_key)["Body"]

    def promote(self, object_key: str) -> str:
        prefix, identifier = _validated_key(object_key, {"quarantine"})
        clean_key = f"clean/{identifier}"
        self.client.copy_object(
            Bucket=self.bucket,
            Key=clean_key,
            CopySource={"Bucket": self.bucket, "Key": f"{prefix}/{identifier}"},
            ServerSideEncryption="AES256",
            MetadataDirective="COPY",
        )
        # Do not delete quarantine until the clean copy has succeeded.
        self.client.delete_object(Bucket=self.bucket, Key=f"{prefix}/{identifier}")
        return clean_key

    def delete(self, object_key: str) -> None:
        _validated_key(object_key, {"quarantine", "clean"})
        self.client.delete_object(Bucket=self.bucket, Key=object_key)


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
