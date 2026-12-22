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


@pytest.mark.parametrize("key", ["../secret", "/etc/passwd", "not-a-uuid", "a" * 32])
def test_open_rejects_untrusted_or_invalid_keys(tmp_path, key):
    storage = LocalPrivateStorage(tmp_path / "private")
    with pytest.raises(ValueError, match="storage key"):
        storage.open(key)


def test_storage_does_not_overwrite_existing_object(tmp_path):
    storage = LocalPrivateStorage(tmp_path / "private")
    first = storage.put(io.BytesIO(b"first"), max_bytes=20)
    with storage.open(first.key) as stream:
        assert stream.read() == b"first"
