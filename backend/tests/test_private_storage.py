import hashlib
from io import BytesIO

import pytest
from fastapi import HTTPException

from app.private_storage import resolve_private_file, store_pdf


def test_store_pdf_uses_opaque_key_and_records_sha256(tmp_path):
    payload = b"%PDF-1.7\nprivate test content"
    key, size, digest = store_pdf(BytesIO(payload), str(tmp_path), 1024)
    stored = resolve_private_file(str(tmp_path), key)
    assert stored.read_bytes() == payload
    assert size == len(payload)
    assert digest == hashlib.sha256(payload).hexdigest()
    assert stored.name == key
    assert stored.stat().st_mode & 0o777 == 0o600


def test_store_pdf_rejects_non_pdf(tmp_path):
    with pytest.raises(HTTPException) as error:
        store_pdf(BytesIO(b"not a pdf"), str(tmp_path), 1024)
    assert error.value.status_code == 415


def test_store_pdf_enforces_maximum_size(tmp_path):
    with pytest.raises(HTTPException) as error:
        store_pdf(BytesIO(b"%PDF-1.7\n" + b"x" * 100), str(tmp_path), 20)
    assert error.value.status_code == 413


def test_storage_key_cannot_escape_private_root(tmp_path):
    with pytest.raises(HTTPException) as error:
        resolve_private_file(str(tmp_path), "../../etc/passwd")
    assert error.value.status_code == 404
