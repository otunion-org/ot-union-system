import hashlib
import io

import pytest

from app.storage import LocalPrivateStorage


def test_put_stores_immutable_bytes_and_returns_digest(tmp_path):
    storage = LocalPrivateStorage(tmp_path / "private")
    payload = b"OT UNION confidential document"
    stored = storage.put(io.BytesIO(payload), max_bytes=1024)

    assert stored.byte_size == len(payload)
    assert stored.sha256 == hashlib.sha256(payload).hexdigest()
    assert storage.exists(stored.key)
    with storage.open(stored.key) as stream:
        assert stream.read() == payload


def test_put_rejects_oversized_content_without_leaving_object(tmp_path):
    root = tmp_path / "private"
    storage = LocalPrivateStorage(root)

    with pytest.raises(ValueError, match="size limit"):
        storage.put(io.BytesIO(b"12345"), max_bytes=4)

    assert list(root.iterdir()) == []


@pytest.mark.parametrize("key", ["../secret", "/etc/passwd", "not-a-uuid", "z" * 32])
def test_open_rejects_untrusted_or_invalid_keys(tmp_path, key):
    storage = LocalPrivateStorage(tmp_path / "private")
    with pytest.raises(ValueError, match="storage key"):
        storage.open(key)


def test_storage_does_not_overwrite_existing_object(tmp_path):
    storage = LocalPrivateStorage(tmp_path / "private")
    first = storage.put(io.BytesIO(b"first"), max_bytes=20)
    with storage.open(first.key) as stream:
        assert stream.read() == b"first"


def test_verify_confirms_stored_bytes_against_metadata(tmp_path):
    storage = LocalPrivateStorage(tmp_path / "private")
    payload = b"signed-document-candidate"
    stored = storage.put(io.BytesIO(payload), max_bytes=1024)

    assert storage.verify(stored.key, stored.sha256, stored.byte_size) is True
    assert storage.verify(stored.key, hashlib.sha256(b"other").hexdigest(), stored.byte_size) is False
    assert storage.verify(stored.key, stored.sha256, stored.byte_size + 1) is False


def test_verify_rejects_malformed_expected_metadata(tmp_path):
    storage = LocalPrivateStorage(tmp_path / "private")
    stored = storage.put(io.BytesIO(b"payload"), max_bytes=1024)

    with pytest.raises(ValueError, match="metadata"):
        storage.verify(stored.key, "not-a-hash", stored.byte_size)


def test_delete_removes_only_the_requested_object(tmp_path):
    storage = LocalPrivateStorage(tmp_path / "private")
    first = storage.put(io.BytesIO(b"first-object"), max_bytes=1024)
    second = storage.put(io.BytesIO(b"second-object"), max_bytes=1024)

    assert storage.delete(first.key) is True
    assert storage.delete(first.key) is False
    assert storage.exists(first.key) is False
    assert storage.exists(second.key) is True


def test_delete_rejects_invalid_keys(tmp_path):
    storage = LocalPrivateStorage(tmp_path / "private")
    with pytest.raises(ValueError, match="storage key"):
        storage.delete("../outside")


def test_put_rejects_empty_content_without_leaving_object(tmp_path):
    root = tmp_path / "private"
    storage = LocalPrivateStorage(root)

    with pytest.raises(ValueError, match="Empty files"):
        storage.put(io.BytesIO(b""), max_bytes=1024)

    assert list(root.iterdir()) == []
