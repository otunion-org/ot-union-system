import hashlib
import io

import pytest

from app.storage import PrivateFilesystemStorage, StorageNotConfigured, get_document_storage
from app import storage


def test_private_filesystem_storage_writes_private_object_and_checksum(tmp_path):
    store = PrivateFilesystemStorage(tmp_path / "private")
    payload = b"OT UNION test document"
    saved = store.put(io.BytesIO(payload), max_bytes=1024)

    path = tmp_path / "private" / saved.object_key
    assert path.read_bytes() == payload
    assert saved.size_bytes == len(payload)
    assert saved.checksum_sha256 == hashlib.sha256(payload).hexdigest()
    assert path.stat().st_mode & 0o777 == 0o600
    assert (tmp_path / "private").stat().st_mode & 0o777 == 0o700


def test_storage_rejects_oversized_upload_and_cleans_partial_file(tmp_path):
    store = PrivateFilesystemStorage(tmp_path / "private")
    with pytest.raises(ValueError, match="size limit"):
        store.put(io.BytesIO(b"0123456789"), max_bytes=4)
    assert list((tmp_path / "private" / "quarantine").iterdir()) == []


@pytest.mark.parametrize("key", ["../secret", "/etc/passwd", "not-a-uuid"])
def test_storage_rejects_untrusted_object_keys(tmp_path, key):
    store = PrivateFilesystemStorage(tmp_path / "private")
    with pytest.raises(ValueError, match="object key"):
        store.delete(key)


def test_storage_fails_closed_when_backend_disabled(monkeypatch):
    monkeypatch.setattr(storage.settings, "document_storage_backend", "disabled")
    with pytest.raises(StorageNotConfigured):
        get_document_storage()


def test_filesystem_backend_is_rejected_in_production(monkeypatch, tmp_path):
    monkeypatch.setattr(storage.settings, "document_storage_backend", "filesystem")
    monkeypatch.setattr(storage.settings, "app_env", "production")
    monkeypatch.setattr(storage.settings, "document_storage_root", str(tmp_path))
    with pytest.raises(StorageNotConfigured):
        get_document_storage()


class FakeS3Client:
    def __init__(self):
        self.uploads = []
        self.deletions = []

    def put_object(self, **kwargs):
        body = kwargs["Body"]
        self.uploads.append({
            **{k: v for k, v in kwargs.items() if k != "Body"},
            "body": body.read(),
        })

    def delete_object(self, **kwargs):
        self.deletions.append(kwargs)


def test_s3_adapter_uploads_private_encrypted_object_with_checksum():
    from app.storage import S3PrivateDocumentStorage

    client = FakeS3Client()
    store = S3PrivateDocumentStorage(bucket="private-test-bucket", client=client)
    payload = b"confidential test bytes"
    result = store.put(io.BytesIO(payload), max_bytes=1024)

    uploaded = client.uploads[0]
    assert uploaded["Bucket"] == "private-test-bucket"
    assert uploaded["Key"] == result.object_key
    assert uploaded["Key"].startswith("quarantine/")
    assert uploaded["body"] == payload
    assert uploaded["ServerSideEncryption"] == "AES256"
    assert uploaded["Metadata"]["sha256"] == hashlib.sha256(payload).hexdigest()
    assert "ACL" not in uploaded
    assert result.size_bytes == len(payload)


def test_s3_adapter_rejects_oversized_payload_before_upload():
    from app.storage import S3PrivateDocumentStorage

    client = FakeS3Client()
    store = S3PrivateDocumentStorage(bucket="private-test-bucket", client=client)
    with pytest.raises(ValueError, match="size limit"):
        store.put(io.BytesIO(b"too large"), max_bytes=2)
    assert client.uploads == []


def test_s3_adapter_delete_accepts_only_uuid_object_keys():
    from app.storage import S3PrivateDocumentStorage

    client = FakeS3Client()
    store = S3PrivateDocumentStorage(bucket="private-test-bucket", client=client)
    with pytest.raises(ValueError, match="object key"):
        store.delete("../public")
    assert client.deletions == []
